import type { TranscriptionParams } from './media.js';
export declare function googleLiveTranscription(key: string | null, p: TranscriptionParams): Promise<{
    text: string;
    language: string;
    duration: number;
}>;
//# sourceMappingURL=media-google-live.d.ts.map