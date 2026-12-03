import type { ChatCompletionChunk, ChatCompletionResponse, ChatMessage } from '@freellmapi/shared/types.js';
import { type CompletionOptions, type KeyValidationResult, type ProviderFetchOptions } from './base.js';
import { OpenAICompatProvider } from './openai-compat.js';
import type { QuotaObservationContext } from '../services/provider-quota.js';
export declare const ZRO_BASE_URL = "https://zro.moonmath.ai/v1";
/** Zro by MoonMath.ai: Free DeepSeek usage resets daily, not monthly. Other
 * models and usage packs can be paid. Only the signed hosted catalog supplies
 * approved free routes; no model seeds or inferred numeric allowance.
 * Docs: https://zro.moonmath.ai/docs/api and /pricing (checked 2026-11-12). */
export declare class ZroProvider extends OpenAICompatProvider {
    constructor();
    protected fetchWithTimeout(url: string, init: RequestInit, timeoutMs?: number, options?: ProviderFetchOptions): Promise<Response>;
    validateKey(apiKey: string, quotaContext?: QuotaObservationContext): Promise<KeyValidationResult>;
    chatCompletion(apiKey: string, messages: ChatMessage[], modelId: string, options?: CompletionOptions, quotaContext?: QuotaObservationContext): Promise<ChatCompletionResponse>;
    streamChatCompletion(apiKey: string, messages: ChatMessage[], modelId: string, options?: CompletionOptions, quotaContext?: QuotaObservationContext): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=zro.d.ts.map