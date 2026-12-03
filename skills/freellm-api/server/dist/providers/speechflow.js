import { BaseProvider } from './base.js';
/** User-entered keyId:keySecret; neither half is a bearer token. */
export function speechFlowCredentials(value) {
    const pair = /^([A-Za-z0-9_.~-]{1,256}):([A-Za-z0-9_.~-]{1,256})$/.exec(value);
    return pair ? { keyId: pair[1], keySecret: pair[2] } : null;
}
export class SpeechFlowProvider extends BaseProvider {
    platform = 'speechflow';
    name = 'SpeechFlow';
    supportsChat = false;
    get supportsKeyValidation() { return false; }
    async validateKey() {
        throw new Error('SpeechFlow has no documented non-generating credential probe; validity is established by the first speech request');
    }
    async chatCompletion() {
        throw Object.assign(new Error('SpeechFlow supports file transcription, not chat'), { status: 400 });
    }
    // eslint-disable-next-line require-yield
    async *streamChatCompletion() {
        throw Object.assign(new Error('SpeechFlow supports file transcription, not chat'), { status: 400 });
    }
}
//# sourceMappingURL=speechflow.js.map