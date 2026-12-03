import type { SpeechParams } from './media.js';
export declare class FreeTtsMediaError extends Error {
    readonly status: number;
    readonly code?: string | undefined;
    readonly retryAfterMs?: number | undefined;
    constructor(message: string, status: number, code?: string | undefined, retryAfterMs?: number | undefined);
}
/** Single logical TTS engine; voice names are parameters, not model rows.
 * Preserve the provider's spoken watermark and do not request paid formats. */
export declare function freeTtsSpeech(model: string, key: string | null, p: SpeechParams): Promise<{
    audio: Buffer;
    contentType: string;
}>;
//# sourceMappingURL=media-freetts.d.ts.map