import type { ChatCompletionChunk, ChatCompletionResponse, ChatMessage } from '@freellmapi/shared/types.js';
import type { CompletionOptions, KeyValidationResult, ProviderFetchOptions } from './base.js';
import { OpenAICompatProvider } from './openai-compat.js';
import type { QuotaObservationContext } from '../services/provider-quota.js';
export declare const SILVR_BASE_URL = "https://api.silvrai.net/v1";
/** $3.50/day shared across the catalog, not a grant per model. Only tested
 * signed-catalog rows are routed; no model discovery, seeds or paid fallback.
 * https://silvrai.net/free and / (live checked November 14, 2026). */
export declare class SilvrProvider extends OpenAICompatProvider {
    constructor();
    get supportsKeyValidation(): boolean;
    validateKey(): Promise<KeyValidationResult>;
    protected fetchWithTimeout(url: string, init: RequestInit, timeoutMs?: number, options?: ProviderFetchOptions): Promise<Response>;
    chatCompletion(key: string, messages: ChatMessage[], model: string, options?: CompletionOptions, context?: QuotaObservationContext): Promise<ChatCompletionResponse>;
    streamChatCompletion(key: string, messages: ChatMessage[], model: string, options?: CompletionOptions, context?: QuotaObservationContext): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=silvr.d.ts.map