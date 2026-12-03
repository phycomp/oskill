import type { ImageParams, VideoParams } from './media.js';
export declare class ApifyMediaError extends Error {
    readonly status: number;
    constructor(message: string, status: number);
}
export declare function apifyVideo(model: string, key: string | null, p: VideoParams, caller?: AbortSignal): Promise<{
    video: Buffer<ArrayBufferLike>;
    contentType: string;
}>;
export declare function apifyImage(model: string, key: string | null, p: ImageParams): Promise<Array<{
    b64_json: string;
}>>;
//# sourceMappingURL=media-apify.d.ts.map