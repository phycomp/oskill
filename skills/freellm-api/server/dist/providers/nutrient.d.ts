import type { ChatMessage } from '@freellmapi/shared/types.js';
import { type CompletionOptions, type ProviderFetchOptions } from './base.js';
import { OpenAICompatProvider } from './openai-compat.js';
import type { QuotaObservationContext } from '../services/provider-quota.js';
export declare class NutrientProvider extends OpenAICompatProvider {
    constructor();
    protected fetchWithTimeout(url: string, init: RequestInit, timeoutMs?: number, options?: ProviderFetchOptions): Promise<Response>;
    chatCompletion(key: string, messages: ChatMessage[], model: string, options?: CompletionOptions, quota?: QuotaObservationContext): Promise<import("@freellmapi/shared/types.js").ChatCompletionResponse>;
    streamChatCompletion(key: string, messages: ChatMessage[], model: string, options?: CompletionOptions, quota?: QuotaObservationContext): AsyncGenerator<import("@freellmapi/shared/types.js").ChatCompletionChunk, void, unknown>;
}
//# sourceMappingURL=nutrient.d.ts.map