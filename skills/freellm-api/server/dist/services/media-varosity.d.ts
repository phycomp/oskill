import type { ImageParams, SpeechParams, VideoParams } from './media.js';
export declare class VarosityMediaError extends Error {
    readonly status: number;
    readonly code?: string | undefined;
    readonly retryAfterMs?: number | undefined;
    constructor(message: string, status?: number, code?: string | undefined, retryAfterMs?: number | undefined);
}
export declare function varosityImage(model: string, key: string | null, p: ImageParams): Promise<Array<{
    b64_json: string;
}>>;
export declare function varositySpeech(model: string, key: string | null, p: SpeechParams): Promise<{
    audio: Buffer;
    contentType: string;
}>;
export declare function varosityVideo(model: string, key: string | null, p: VideoParams, clientSignal?: AbortSignal): Promise<{
    video: Buffer;
    contentType: string;
}>;
//# sourceMappingURL=media-varosity.d.ts.map