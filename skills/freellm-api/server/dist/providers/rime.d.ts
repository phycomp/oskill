import type { ChatCompletionChunk, ChatCompletionResponse } from '@freellmapi/shared/types.js';
import { BaseProvider, type KeyValidationResult } from './base.js';
/** Native speech only. Models are delivered by the signed catalog, not seeded
 * when a key is added. The $50 monthly grant is shared across all Rime models. */
export declare class RimeProvider extends BaseProvider {
    readonly platform: "rime";
    readonly name = "Rime";
    readonly supportsChat = false;
    get supportsKeyValidation(): boolean;
    validateKey(): Promise<KeyValidationResult>;
    chatCompletion(): Promise<ChatCompletionResponse>;
    streamChatCompletion(): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=rime.d.ts.map