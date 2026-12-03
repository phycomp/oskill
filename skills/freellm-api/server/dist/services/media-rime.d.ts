import type { SpeechParams, TranscriptionParams } from './media.js';
export declare class RimeMediaError extends Error {
    readonly status: number;
    readonly code?: string | undefined;
    readonly retryAfterMs?: number | undefined;
    constructor(message: string, status: number, code?: string | undefined, retryAfterMs?: number | undefined);
}
/** WAV is the tested native format. Do not mislabel WAV as the caller's MP3. */
export declare function rimeSpeech(model: string, key: string | null, p: SpeechParams): Promise<{
    audio: Buffer;
    contentType: string;
}>;
/** Decode PCM16 WAV without an external ffmpeg dependency on desktop/Docker.
 * Reject compressed or malformed input before opening a paid-capable socket.
 * Stereo is downmixed and common sample rates resampled to native 16k mono. */
export declare function rimePcm(file: Buffer, provider?: string): Buffer;
export declare function rimeTranscription(model: string, key: string | null, p: TranscriptionParams): Promise<{
    text: string;
    language: string;
    duration: number;
}>;
//# sourceMappingURL=media-rime.d.ts.map