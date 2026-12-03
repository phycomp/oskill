import { BaseProvider } from './base.js';
/** Native speech only. Models are delivered by the signed catalog, not seeded
 * when a key is added. The $50 monthly grant is shared across all Rime models. */
export class RimeProvider extends BaseProvider {
    platform = 'rime';
    name = 'Rime';
    supportsChat = false;
    get supportsKeyValidation() { return false; }
    async validateKey() {
        // Public voice lists do not authenticate. Never claim a key is healthy or
        // synthesize billable audio just to validate it; real requests establish it.
        throw new Error('Rime has no documented non-generating credential probe; validity is established by the first speech request');
    }
    async chatCompletion() {
        throw Object.assign(new Error('Rime supports TTS and transcription, not chat'), { status: 400 });
    }
    // eslint-disable-next-line require-yield
    async *streamChatCompletion() {
        throw Object.assign(new Error('Rime supports TTS and transcription, not chat'), { status: 400 });
    }
}
//# sourceMappingURL=rime.js.map