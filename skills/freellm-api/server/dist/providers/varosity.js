import { BaseProvider, providerHttpError } from './base.js';
export const VAROSITY_BASE_URL = 'https://varosity.ai/api';
/** Native media API, not an OpenAI-compatible chat endpoint. Model rows are
 * delivered by the hosted catalog; adding a key never seeds local models. */
export class VarosityProvider extends BaseProvider {
    platform = 'varosity';
    name = 'Varosity';
    supportsChat = false;
    get apiBaseUrl() { return VAROSITY_BASE_URL; }
    async validateKey(apiKey) {
        if (!apiKey.trim())
            return { valid: false, error: 'Varosity API key is required' };
        // The roster is public. This authenticated, non-generating endpoint checks
        // the key without spending the shared account balance.
        const response = await this.fetchWithTimeout(`${VAROSITY_BASE_URL}/v1/credits/balance`, {
            method: 'GET', redirect: 'error', headers: { Authorization: `Bearer ${apiKey}` },
        });
        if (response.status === 401)
            return { valid: false, error: 'Invalid Varosity API key' };
        // 403 can mean insufficient scope, not an invalid credential.
        if (!response.ok)
            throw providerHttpError(response, 'Varosity key validation is inconclusive');
        const body = await response.json();
        if (body?.ok !== true || typeof body.balance_cents !== 'number' || !Number.isFinite(body.balance_cents)) {
            throw new Error('Varosity returned an invalid balance response; key validity is unknown');
        }
        return true;
    }
    async chatCompletion() {
        throw Object.assign(new Error('Varosity supports image, speech/music and video endpoints, not chat'), { status: 400 });
    }
    // eslint-disable-next-line require-yield
    async *streamChatCompletion() {
        throw Object.assign(new Error('Varosity supports image, speech/music and video endpoints, not chat'), { status: 400 });
    }
}
//# sourceMappingURL=varosity.js.map