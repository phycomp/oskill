import type { Platform } from '@freellmapi/shared/types.js';
import type { KeyValidationResult } from './base.js';
import { SearchOnlyProvider } from './search-only.js';
export declare const OUTCRAWL_BASE_URL = "https://api.outcrawl.ai/v1";
export declare class OutcrawlProvider extends SearchOnlyProvider {
    readonly platform: Platform;
    readonly name = "Outcrawl";
    get apiBaseUrl(): string;
    validateKey(apiKey: string): Promise<KeyValidationResult>;
}
//# sourceMappingURL=outcrawl.d.ts.map