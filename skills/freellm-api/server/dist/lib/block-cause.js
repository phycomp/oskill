const CONFIG_LINE = /no provider registered|no enabled\+healthy key|no usable key|decrypt-error|no-resolved-provider|custom-key-mismatch/;
const REASON_LINE = /^(.+?):\s*\d+\s+key\(s\)\s—\s+(.*)$/;
const REASON = /^([^:]+):\d+$/;
const PROVIDER_LIMIT_REASONS = new Set([
    'provider-daily-cap', 'provider-minute-cap', 'provider-daily-token-cap', 'cloudflare-neuron-cap', 'checkin-required',
]);
const KEY_QUOTA_REASONS = new Set([
    'rpm/rpd-limit', 'tpm/tpd-limit', 'monthly-budget-cap', 'key-concurrency',
]);
const IGNORED_REASONS = new Set([
    'already-failed-this-request', 'decrypt-error', 'custom-key-mismatch', 'no-resolved-provider', 'no usable key',
]);
function reasonFamily(reason) {
    if (reason === 'cooldown')
        return 'cooldown';
    if (PROVIDER_LIMIT_REASONS.has(reason))
        return 'provider_limit';
    if (KEY_QUOTA_REASONS.has(reason))
        return 'key_quota';
    if (IGNORED_REASONS.has(reason))
        return undefined;
    return 'other';
}
function attemptFamily(errorClass) {
    // An upstream 429 benches that key on a cooldown (cooldownDecisionForError),
    // so this request's 429 attempt and the next request's `cooldown:N` router
    // line are the same state. Reporting provider_limit here made the first
    // request say provider_limit and the retry say cooldown, and turned the
    // common "one key 429'd, the rest were already cooling" into chain_exhausted.
    if (errorClass === 'rate_limited')
        return 'cooldown';
    if (errorClass === 'daily_quota_exhausted' || errorClass === 'out_of_credits' || errorClass === 'forbidden')
        return 'key_quota';
    return 'other';
}
function onlyFamily(families) {
    if (families.size === 1 && !families.has('other'))
        return [...families][0];
    return 'chain_exhausted';
}
// Single decision per line, shared by baseBlockCause and blockCause,
// so "config line" has one definition. Key line with all ignored tokens is config.
function classifyLine(line) {
    const lower = line.toLowerCase();
    if (lower.includes('ruled out earlier'))
        return 'ignored';
    const match = REASON_LINE.exec(line);
    if (!match)
        return CONFIG_LINE.test(lower) ? 'config' : ['other'];
    const families = [];
    for (const token of match[2].split(', ')) {
        const reason = REASON.exec(token)?.[1] ?? token;
        const family = reasonFamily(reason);
        if (family)
            families.push(family);
    }
    return families.length === 0 ? 'config' : families;
}
export function baseBlockCause(diag, attempts) {
    const families = new Set();
    for (const line of diag) {
        const classified = classifyLine(line);
        if (classified === 'ignored' || classified === 'config')
            continue;
        for (const family of classified)
            families.add(family);
    }
    for (const attempt of attempts)
        families.add(attemptFamily(attempt.errorClass));
    return onlyFamily(families);
}
export function blockCause(input) {
    if (input.status !== 429)
        return undefined;
    const diag = input.diag ?? [];
    const noVision = (line) => line.toLowerCase().includes('no vision support');
    // With requireVision, the vision line is filtered out first;
    // without it, such a line is `other` for the base. The detail is the base cause,
    // no adjustment: chain_exhausted remains chain_exhausted.
    const diagForBase = input.requireVision ? diag.filter(l => !noVision(l)) : diag;
    const cause = baseBlockCause(diagForBase, input.attempts);
    return input.requireVision
        ? { cause: 'vision_quota_exhausted', detail: cause }
        : { cause };
}
//# sourceMappingURL=block-cause.js.map