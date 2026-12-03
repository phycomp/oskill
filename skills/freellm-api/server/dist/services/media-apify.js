import { setTimeout as sleep } from 'node:timers/promises';
import { proxyFetch } from '../lib/proxy.js';
import { APIFY_ORIGIN } from '../providers/apify.js';
const pndaResult = (row, model) => row.success === true && row.freePlan === true && row.model === model;
const pnda = (actor, duration, cap, resolution, aspect) => ({
    kind: 'video', actor, timeout: 300, cap, duration, aspect,
    body: (model, prompt, requested) => ({ model, prompt, duration, ...(requested ? { aspectRatio: requested } : {}),
        ...(resolution ? { resolution } : {}), optimizePrompt: false, qualityScore: false }),
    valid: (row, model) => pndaResult(row, model) && row.durationSeconds === duration,
});
const routes = new Map([
    ['lightricks/ltx-2-fast', pnda('pnda~ltx-video-generator', 6, 1.22, '1080p', '16:9')],
    ['kwaivgi/kling-v2.5-turbo-pro', pnda('pnda~kling-video-generator', 5, 1.77, undefined, '16:9')],
    // Tested without an aspect ratio (the Actor reports 'auto'), so none is sent or accepted.
    ['bytedance/seedance-1-pro-fast', pnda('pnda~ai-video-generator', 2, 0.18, '480p')],
    ['wan-video/wan-2.2-fast', pnda('pnda~wan-video-generator', 5, 0.39, '480p')],
    // With a 300 s run timeout this Actor skips the job ("close to its timeout") and makes nothing.
    ['LTX-2.5', {
            kind: 'video', actor: 'deapi~ltx-video-generator', timeout: 1200, cap: 0.15, duration: 5, aspect: '16:9',
            body: (_model, prompt) => ({ prompt, duration: '5', aspectRatio: '16:9' }),
            valid: (row, model) => row.status === 'success' && row.model === model && row.billedEvent === 'video-5s' && row.error == null &&
                typeof row.durationSeconds === 'number' && Math.abs(row.durationSeconds - 5) <= 0.25,
        }],
    ['black-forest-labs/flux-schnell', {
            kind: 'image', actor: 'pnda~flux-image-generator', timeout: 300, cap: 0.025,
            body: (model, prompt) => ({ model, prompt, numOutputs: 1, optimizePrompt: false, qualityScore: false }), valid: pndaResult,
        }],
]);
export class ApifyMediaError extends Error {
    status;
    constructor(message, status) {
        super(message);
        this.status = status;
    }
}
const fail = (message, status = 502) => { throw new ApifyMediaError(message, status); };
const opaqueId = (value) => typeof value === 'string' && /^[A-Za-z0-9]{1,64}$/.test(value);
const PNG = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
async function bytes(r, cap) {
    if (!r.body || Number(r.headers.get('content-length')) > cap) {
        await r.body?.cancel();
        return fail('Missing or oversized Apify response');
    }
    const reader = r.body.getReader(), chunks = [];
    let length = 0;
    try {
        for (;;) {
            const part = await reader.read();
            if (part.done)
                break;
            length += part.value.length;
            if (length > cap) {
                await reader.cancel();
                return fail('Oversized Apify response');
            }
            chunks.push(Buffer.from(part.value));
        }
        return Buffer.concat(chunks, length);
    }
    finally {
        reader.releaseLock();
    }
}
/** Runs one validated free-plan configuration: no arbitrary actors, premium variants,
 * redirects, paid plans, or retries of a potentially billable submission. */
async function run(route, model, key, prompt, aspect, caller) {
    const timeout = AbortSignal.timeout(330_000), signal = caller ? AbortSignal.any([caller, timeout]) : timeout;
    async function call(path, body) {
        signal.throwIfAborted();
        const r = await proxyFetch(APIFY_ORIGIN + path, {
            method: body ? 'POST' : 'GET', headers: { Authorization: 'Bearer ' + key, ...(body ? { 'Content-Type': 'application/json' } : {}) },
            body: body ? JSON.stringify(body) : undefined, signal, redirect: 'error',
        }, 'apify', route.kind, 45_000);
        if (!r.ok) {
            await r.body?.cancel();
            return fail('Apify returned HTTP ' + r.status, r.status);
        }
        return r;
    }
    async function json(path, body) {
        return JSON.parse((await bytes(await call(path, body), 512 * 1024)).toString('utf8'));
    }
    const [me, limits] = await Promise.all([
        json('/v2/users/me'),
        json('/v2/users/me/limits'),
    ]);
    const cap = limits.data?.limits?.maxMonthlyUsageUsd, used = limits.data?.current?.monthlyUsageUsd;
    const plan = me.data?.plan;
    if ((typeof plan === 'string' ? plan : plan?.id ?? plan?.name)?.toUpperCase() !== 'FREE' || me.data?.isPaying !== false ||
        typeof cap !== 'number' || !Number.isFinite(cap) || cap <= 0 || cap > 5 ||
        typeof used !== 'number' || !Number.isFinite(used) || used < 0 || cap - used < route.cap)
        return fail('Apify requires enough included credit on a hard-capped Free account', 429);
    let job = (await json('/v2/acts/' + route.actor + '/runs?timeout=' + route.timeout +
        '&maxTotalChargeUsd=' + route.cap + '&permissionLevel=LIMITED_PERMISSIONS', route.body(model, prompt, aspect))).data;
    const runId = job?.id;
    if (!opaqueId(runId))
        return fail('Invalid Apify run ID');
    while (job?.status === 'RUNNING' || job?.status === 'READY') {
        await sleep(3000, undefined, { signal });
        job = (await json('/v2/actor-runs/' + runId)).data;
        if (job?.id !== runId)
            return fail('Mismatched Apify run');
    }
    if (job?.status !== 'SUCCEEDED' || !opaqueId(job.defaultDatasetId) || !opaqueId(job.defaultKeyValueStoreId))
        return fail('Apify ' + route.kind + ' job did not complete');
    const rows = await json('/v2/datasets/' + job.defaultDatasetId + '/items?limit=1&clean=1');
    const row = Array.isArray(rows) ? rows[0] : undefined;
    if (row?.status === 'free-plan-limit')
        return fail('Apify free ' + route.kind + ' allowance reached', 429);
    if (row?.status === 'skipped')
        return fail('Apify skipped the ' + route.kind + ' job and made nothing');
    const location = route.kind === 'image' ? row?.imageUrl : row?.videoUrl;
    if (!row || !route.valid(row, model) || typeof location !== 'string')
        return fail('Missing, failed or substituted Apify ' + route.kind + ' result');
    const expected = '/v2/key-value-stores/' + job.defaultKeyValueStoreId + '/records/';
    // Reconstruct the request on the fixed API origin. Never attach a token to an actor-supplied URL.
    const url = URL.canParse(location) ? new URL(location) : undefined;
    if (!url || url.origin !== APIFY_ORIGIN || url.username || url.password || !url.pathname.startsWith(expected))
        return fail('Invalid Apify ' + route.kind + ' location');
    const record = url.pathname.slice(expected.length);
    if (!/^[A-Za-z0-9_-][A-Za-z0-9._-]{0,127}$/.test(record) || record.includes('..'))
        return fail('Invalid Apify ' + route.kind + ' record');
    return bytes(await call(expected + record), (route.kind === 'image' ? 16 : 64) * 1024 * 1024);
}
export async function apifyVideo(model, key, p, caller) {
    const route = routes.get(model);
    if (route?.kind !== 'video')
        return fail('Unknown free Apify video model', 400);
    if (!key)
        return fail('Apify token required', 401);
    if (p.image !== undefined || p.seed !== undefined || p.audio !== undefined ||
        (p.duration !== undefined && p.duration !== route.duration) ||
        (p.aspectRatio !== undefined && p.aspectRatio !== route.aspect)) {
        return fail('Unsupported option for this free Apify video configuration', 400);
    }
    const video = await run(route, model, key, p.prompt, p.aspectRatio, caller);
    if (video.length < 24 || video.toString('ascii', 4, 8) !== 'ftyp')
        return fail('Invalid Apify MP4');
    return { video, contentType: 'video/mp4' };
}
export async function apifyImage(model, key, p) {
    const route = routes.get(model);
    if (route?.kind !== 'image')
        return fail('Unknown free Apify image model', 400);
    if (!key)
        return fail('Apify token required', 401);
    // The free plan makes one 1024x1024 image (measured on the validated run); no other size was validated.
    if ((p.n !== undefined && p.n !== 1) || (p.size !== undefined && p.size !== '1024x1024'))
        return fail('This free Apify image configuration makes one 1024x1024 image', 400);
    const image = await run(route, model, key, p.prompt, undefined);
    if (!image.subarray(0, 8).equals(PNG))
        return fail('Invalid Apify PNG');
    return [{ b64_json: image.toString('base64') }];
}
//# sourceMappingURL=media-apify.js.map