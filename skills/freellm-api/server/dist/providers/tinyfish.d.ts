import type { KeyValidationResult } from './base.js';
import { SearchOnlyProvider } from './search-only.js';
export declare const TINYFISH_SEARCH_URL = "https://api.search.tinyfish.ai/";
export declare const TINYFISH_FETCH_URL = "https://api.fetch.tinyfish.ai/";
export declare class TinyFishProvider extends SearchOnlyProvider {
    readonly platform: "tinyfish";
    readonly name = "TinyFish";
    get supportsKeyPolling(): boolean;
    validateKey(apiKey: string): Promise<KeyValidationResult>;
}
//# sourceMappingURL=tinyfish.d.ts.map