import { SearchOnlyProvider } from './search-only.js';
export const OUTCRAWL_BASE_URL = 'https://api.outcrawl.ai/v1';
// Outcrawl (outcrawl.ai): 1,000 free credits a month, no card. The key is a
// bearer token. Validation reads the account's credit balance, which spends
// nothing.
export class OutcrawlProvider extends SearchOnlyProvider {
    platform = 'outcrawl';
    name = 'Outcrawl';
    get apiBaseUrl() { return OUTCRAWL_BASE_URL; }
    async validateKey(apiKey) {
        return this.probe(`${OUTCRAWL_BASE_URL}/credits`, {
            method: 'GET',
            headers: { Authorization: `Bearer ${apiKey}` },
        });
    }
}
//# sourceMappingURL=outcrawl.js.map