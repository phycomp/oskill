import { type KeyValidationResult } from './base.js';
import { OpenAICompatProvider } from './openai-compat.js';
export declare const LLMKIWI_BASE_URL = "https://api.llm.kiwi/v1";
export declare class LlmKiwiProvider extends OpenAICompatProvider {
    constructor();
    get supportsKeyPolling(): boolean;
    validateKey(apiKey: string): Promise<KeyValidationResult>;
}
//# sourceMappingURL=llmkiwi.d.ts.map