import type { ChatCompletionChunk, ChatCompletionResponse } from '@freellmapi/shared/types.js';
import { BaseProvider, type KeyValidationResult } from './base.js';
/** User-entered keyId:keySecret; neither half is a bearer token. */
export declare function speechFlowCredentials(value: string): {
    keyId: string;
    keySecret: string;
} | null;
export declare class SpeechFlowProvider extends BaseProvider {
    readonly platform: "speechflow";
    readonly name = "SpeechFlow";
    readonly supportsChat = false;
    get supportsKeyValidation(): boolean;
    validateKey(): Promise<KeyValidationResult>;
    chatCompletion(): Promise<ChatCompletionResponse>;
    streamChatCompletion(): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=speechflow.d.ts.map