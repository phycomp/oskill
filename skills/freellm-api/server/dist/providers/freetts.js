import { BaseProvider } from './base.js';
/** Local, personal BYOK speech. The public voice list does not validate a key;
 * adding a credential must never generate audio or seed tier-gated models. */
export class FreeTtsProvider extends BaseProvider {
    platform = 'freetts';
    name = 'FreeTTS';
    supportsChat = false;
    get supportsKeyValidation() { return false; }
    async validateKey() {
        throw new Error('FreeTTS key validity is established by the first speech request, not its public voice list');
    }
    async chatCompletion() {
        throw Object.assign(new Error('FreeTTS supports text-to-speech, not chat'), { status: 400 });
    }
    // eslint-disable-next-line require-yield
    async *streamChatCompletion() {
        throw Object.assign(new Error('FreeTTS supports text-to-speech, not chat'), { status: 400 });
    }
}
//# sourceMappingURL=freetts.js.map