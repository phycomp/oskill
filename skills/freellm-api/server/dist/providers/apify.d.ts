import type { ChatCompletionChunk, ChatCompletionResponse } from '@freellmapi/shared/types.js';
import { BaseProvider, type KeyValidationResult } from './base.js';
export declare const APIFY_ORIGIN = "https://api.apify.com";
/** Video and images only. Never start a paid-per-event Actor to validate a token. */
export declare class ApifyProvider extends BaseProvider {
    readonly platform: "apify";
    readonly name = "Apify";
    readonly supportsChat = false;
    validateKey(token: string): Promise<KeyValidationResult>;
    chatCompletion(): Promise<ChatCompletionResponse>;
    streamChatCompletion(): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=apify.d.ts.map