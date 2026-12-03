import type { TranscriptionParams } from './media.js';
/** OVH exposes Solaria through Gladia Live, not the Whisper file endpoint. */
export declare function solariaTranscription(p: TranscriptionParams): Promise<{
    text: string;
    language: string;
    duration: number;
}>;
//# sourceMappingURL=media-solaria.d.ts.map