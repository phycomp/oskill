import type { ChatCompletionChunk, ChatCompletionResponse, ChatMessage } from '@freellmapi/shared/types.js';
import { BaseProvider, type CompletionOptions } from './base.js';
export declare class PuterProvider extends BaseProvider {
    readonly platform: "puter";
    readonly name = "Puter";
    validateKey(key: string): Promise<boolean>;
    private call;
    chatCompletion(key: string, messages: ChatMessage[], model: string, opts?: CompletionOptions): Promise<ChatCompletionResponse>;
    streamChatCompletion(key: string, messages: ChatMessage[], model: string, opts?: CompletionOptions): AsyncGenerator<ChatCompletionChunk>;
}
//# sourceMappingURL=puter.d.ts.map