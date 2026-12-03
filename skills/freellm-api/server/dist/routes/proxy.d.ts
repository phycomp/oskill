import type { Request } from 'express';
import type { ChatMessage } from '@freellmapi/shared/types.js';
import { isRetryableError, isPaymentRequiredError, isModelNotFoundError, isModelAccessForbiddenError } from '../lib/error-classify.js';
import { logRequest } from '../lib/request-log.js';
import { exhaustedRetryError } from '../lib/fallback-loop.js';
export declare const proxyRouter: import("express-serve-static-core").Router;
export { timingSafeStringEqual } from '../lib/system-prompt.js';
export declare function extractApiToken(req: Request): string | undefined;
export declare function getRequestGroupId(req: Request): string;
type TraceEvent = 'start' | 'next' | 'ok' | 'fail';
export declare function traceRouteEvent(scope: 'Proxy' | 'Responses', opts: {
    event: TraceEvent;
    requestId: string;
    attempt: number;
    platform: string;
    model: string;
    requestedModel?: string;
    latencyMs?: number;
    inputTokens?: number;
    outputTokens?: number;
    error?: string;
}): void;
export { exhaustedRetryError };
export declare function clearReasoningMemory(): void;
/**
 * The messages that identify a conversation for sticky routing, context
 * handoff and reasoning replay. Take it BEFORE compression: the aging and
 * budget engines rewrite or drop old user turns, and the session key hashes
 * the first one, so a compressed request would otherwise look like a new
 * conversation (#1889). The first user turn is snapshotted as text so an
 * in-place rewrite of its content cannot change the key either.
 */
export declare function sessionIdentityMessages(messages: ChatMessage[]): ChatMessage[];
export declare function getStickyModel(messages: ChatMessage[], sessionIdHeader?: string, strategyKey?: string): number | undefined;
export declare function setStickyModel(messages: ChatMessage[], modelDbId: number, sessionIdHeader?: string, strategyKey?: string): void;
export declare function providerSafeStop(stop: string | string[] | undefined): string | string[] | undefined;
export { isRetryableError, isPaymentRequiredError, isModelNotFoundError, isModelAccessForbiddenError };
export declare function streamChunkText(chunk: any): string;
export declare function streamReasoningText(chunk: any): string;
export declare function completionReasoningText(result: any): string;
export { logRequest };
//# sourceMappingURL=proxy.d.ts.map