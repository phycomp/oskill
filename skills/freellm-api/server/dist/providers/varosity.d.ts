import type { ChatCompletionChunk, ChatCompletionResponse } from '@freellmapi/shared/types.js';
import { BaseProvider, type KeyValidationResult } from './base.js';
export declare const VAROSITY_BASE_URL = "https://varosity.ai/api";
/** Native media API, not an OpenAI-compatible chat endpoint. Model rows are
 * delivered by the hosted catalog; adding a key never seeds local models. */
export declare class VarosityProvider extends BaseProvider {
    readonly platform: "varosity";
    readonly name = "Varosity";
    readonly supportsChat = false;
    get apiBaseUrl(): string;
    validateKey(apiKey: string): Promise<KeyValidationResult>;
    chatCompletion(): Promise<ChatCompletionResponse>;
    streamChatCompletion(): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=varosity.d.ts.map