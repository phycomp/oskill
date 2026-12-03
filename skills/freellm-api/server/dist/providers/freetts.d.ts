import type { ChatCompletionChunk, ChatCompletionResponse } from '@freellmapi/shared/types.js';
import { BaseProvider, type KeyValidationResult } from './base.js';
/** Local, personal BYOK speech. The public voice list does not validate a key;
 * adding a credential must never generate audio or seed tier-gated models. */
export declare class FreeTtsProvider extends BaseProvider {
    readonly platform: "freetts";
    readonly name = "FreeTTS";
    readonly supportsChat = false;
    get supportsKeyValidation(): boolean;
    validateKey(): Promise<KeyValidationResult>;
    chatCompletion(): Promise<ChatCompletionResponse>;
    streamChatCompletion(): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=freetts.d.ts.map