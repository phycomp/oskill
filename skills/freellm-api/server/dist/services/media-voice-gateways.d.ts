import type { SpeechParams, TranscriptionParams } from './media.js';
export declare class VoiceGatewayMediaError extends Error {
    readonly status: number;
    readonly code?: string | undefined;
    readonly retryAfterMs?: number | undefined;
    constructor(message: string, status: number, code?: string | undefined, retryAfterMs?: number | undefined);
}
export declare const CARTESIA_VERSION = "2026-08-14";
/** Defaults are the same voices that passed the live tests on all three model
 * versions. No cloning, voice discovery or synthetic quota-spending key probe. */
export declare function voiceGatewaySpeech(platform: 'typecast' | 'cartesia', model: string, key: string | null, p: SpeechParams): Promise<{
    audio: Buffer;
    contentType: string;
}>;
export declare function cartesiaTranscription(model: string, key: string | null, p: TranscriptionParams): Promise<{
    text: string;
    language?: string;
    duration?: number;
}>;
//# sourceMappingURL=media-voice-gateways.d.ts.map