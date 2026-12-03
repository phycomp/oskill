import type { ChatCompletionChunk, ChatCompletionResponse, ChatMessage } from '@freellmapi/shared/types.js';
import type { CompletionOptions, KeyValidationResult, ProviderFetchOptions } from './base.js';
import type { QuotaObservationContext } from '../services/provider-quota.js';
import { OpenAICompatProvider } from './openai-compat.js';
export declare const FREEMODEL_BASE_URL = "https://freemodel.in/v1";
/** Personal BYOK client. The account's monthly allowance is shared by every
 * route and requires Telegram verification. A funded wallet can incur charges
 * after that allowance: see docs/en/providers/freemodel.md. No model seeds or
 * public roster discovery: model delivery stays in the signed catalog.
 * Docs: https://freemodel.in/docs/coding-agents */
export declare class FreeModelProvider extends OpenAICompatProvider {
    constructor();
    get supportsKeyValidation(): boolean;
    validateKey(apiKey: string): Promise<KeyValidationResult>;
    protected fetchWithTimeout(url: string, init: RequestInit, timeoutMs?: number, options?: ProviderFetchOptions): Promise<Response>;
    chatCompletion(apiKey: string, messages: ChatMessage[], modelId: string, options?: CompletionOptions, quotaContext?: QuotaObservationContext): Promise<ChatCompletionResponse>;
    streamChatCompletion(apiKey: string, messages: ChatMessage[], modelId: string, options?: CompletionOptions, quotaContext?: QuotaObservationContext): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=freemodel.d.ts.map