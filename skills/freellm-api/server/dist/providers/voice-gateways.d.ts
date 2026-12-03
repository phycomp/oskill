import type { ChatCompletionChunk, ChatCompletionResponse } from '@freellmapi/shared/types.js';
import { BaseProvider, type KeyValidationResult } from './base.js';
/** Native speech APIs, not OpenAI chat endpoints. Their model/voice lists are
 * not credential probes. Never spend the monthly grant while adding a key or
 * seed model rows ahead of the signed catalog's existing 30-day release gate. */
declare class NativeSpeechProvider extends BaseProvider {
    readonly platform: 'typecast' | 'cartesia';
    readonly name: string;
    readonly supportsChat = false;
    constructor(platform: 'typecast' | 'cartesia', name: string);
    get supportsKeyValidation(): boolean;
    validateKey(): Promise<KeyValidationResult>;
    chatCompletion(): Promise<ChatCompletionResponse>;
    streamChatCompletion(): AsyncGenerator<ChatCompletionChunk>;
}
export declare class TypecastProvider extends NativeSpeechProvider {
    constructor();
}
export declare class CartesiaProvider extends NativeSpeechProvider {
    constructor();
}
export {};
//# sourceMappingURL=voice-gateways.d.ts.map