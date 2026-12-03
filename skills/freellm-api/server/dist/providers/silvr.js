import { OpenAICompatProvider } from './openai-compat.js';
export const SILVR_BASE_URL = 'https://api.silvrai.net/v1';
function checkModel(requested, returned) {
    if (returned !== requested)
        throw Object.assign(new Error('SilvR returned a different or missing model identity'), { status: 502 });
}
/** $3.50/day shared across the catalog, not a grant per model. Only tested
 * signed-catalog rows are routed; no model discovery, seeds or paid fallback.
 * https://silvrai.net/free and / (live checked November 14, 2026). */
export class SilvrProvider extends OpenAICompatProvider {
    constructor() { super({ platform: 'silvr', name: 'SilvR AI', baseUrl: SILVR_BASE_URL }); }
    get supportsKeyValidation() { return false; }
    async validateKey() {
        throw new Error('SilvR key validity is established by the first completion, not its model list');
    }
    fetchWithTimeout(url, init, timeoutMs, options) {
        return super.fetchWithTimeout(url, { ...init, redirect: 'error' }, timeoutMs, options);
    }
    async chatCompletion(key, messages, model, options, context) {
        const result = await super.chatCompletion(key, messages, model, options, context);
        checkModel(model, result.model);
        if (!result.choices?.some(c => typeof c.message?.content === 'string' && c.message.content.trim() || c.message?.tool_calls?.length)) {
            throw Object.assign(new Error('SilvR returned an empty completion'), { status: 502 });
        }
        return result;
    }
    async *streamChatCompletion(key, messages, model, options, context) {
        let identified = false;
        for await (const chunk of super.streamChatCompletion(key, messages, model, options, context)) {
            if ('error' in chunk || !Array.isArray(chunk.choices)) {
                throw Object.assign(new Error('SilvR returned an upstream stream error or malformed event'), { status: 502 });
            }
            if (chunk.model || chunk.choices.length || !identified) {
                checkModel(model, chunk.model);
                identified = true;
            }
            yield chunk;
        }
        if (!identified)
            checkModel(model, undefined);
    }
}
//# sourceMappingURL=silvr.js.map