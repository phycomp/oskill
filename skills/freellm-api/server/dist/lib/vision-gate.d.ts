import type { ChatMessage } from '@freellmapi/shared/types.js';
export interface ImagePlacement {
    /** Total image blocks across all messages. */
    images: number;
    /** True when at least one image sits in a turn before the last user turn. */
    inHistory: boolean;
    /** True when the last user turn itself carries an image. */
    inLatest: boolean;
}
export declare function imagePlacement(messages: ChatMessage[]): ImagePlacement;
export declare function noVisionModelMessage(enabledInChain: number, placement?: ImagePlacement): string;
export interface VisionBlockedLog {
    surface: string;
    stage: 'precheck' | 'routing';
    requestId?: string;
    placement?: ImagePlacement;
    messages?: number;
    enabledInChain?: number;
    routable?: number;
    candidates?: number;
}
/**
 * One structured line per blocked image request, so an operator can tell
 * "no vision model" from a quota problem in the server log (#2062). The event
 * is `history_vision_blocked` when the only images are in re-sent history,
 * `vision_blocked` otherwise.
 */
export declare function logVisionBlocked(info: VisionBlockedLog): void;
/**
 * Returns null when the request can go on to routing, or the 422 message to
 * send. Logs the blocked case.
 */
export declare function checkVisionCapacity(messages: ChatMessage[], surface: string, requestId?: string): string | null;
//# sourceMappingURL=vision-gate.d.ts.map