import { BaseProvider, providerHttpError } from './base.js';
export const APIFY_ORIGIN = 'https://api.apify.com';
/** Video and images only. Never start a paid-per-event Actor to validate a token. */
export class ApifyProvider extends BaseProvider {
    platform = 'apify';
    name = 'Apify';
    supportsChat = false;
    async validateKey(token) {
        const res = await this.fetchWithTimeout(APIFY_ORIGIN + '/v2/users/me/limits', {
            headers: { Authorization: 'Bearer ' + token }, redirect: 'error',
        });
        await res.body?.cancel();
        if (res.ok)
            return true;
        if (res.status === 401)
            return { valid: false, error: 'Invalid Apify credential' };
        throw providerHttpError(res, 'Apify credential check unavailable');
    }
    async chatCompletion() { throw new Error('Apify serves video and images only'); }
    // eslint-disable-next-line require-yield
    async *streamChatCompletion() { throw new Error('Apify serves video and images only'); }
}
//# sourceMappingURL=apify.js.map