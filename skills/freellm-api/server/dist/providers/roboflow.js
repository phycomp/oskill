import { BaseProvider } from './base.js';
/** Roboflow CLIP is embeddings-only. Rows arrive via the signed catalog. */
export class RoboflowProvider extends BaseProvider {
    platform = 'roboflow';
    name = 'Roboflow';
    supportsChat = false;
    get supportsKeyValidation() { return false; }
    async validateKey() {
        throw new Error('Roboflow key validity is established by the first authenticated embedding request');
    }
    async chatCompletion() {
        throw Object.assign(new Error('Roboflow supports embeddings, not chat'), { status: 400 });
    }
    // eslint-disable-next-line require-yield
    async *streamChatCompletion() {
        throw Object.assign(new Error('Roboflow supports embeddings, not chat'), { status: 400 });
    }
}
//# sourceMappingURL=roboflow.js.map