import type { ChatCompletionChunk, ChatCompletionResponse } from '@freellmapi/shared/types.js';
import { BaseProvider, type KeyValidationResult } from './base.js';
/** Roboflow CLIP is embeddings-only. Rows arrive via the signed catalog. */
export declare class RoboflowProvider extends BaseProvider {
    readonly platform: "roboflow";
    readonly name = "Roboflow";
    readonly supportsChat = false;
    get supportsKeyValidation(): boolean;
    validateKey(): Promise<KeyValidationResult>;
    chatCompletion(): Promise<ChatCompletionResponse>;
    streamChatCompletion(): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=roboflow.d.ts.map