import type { Request, Response } from 'express';
import type { ReasoningEffort } from '../lib/sampling-params.js';
export declare const anthropicRouter: import("express-serve-static-core").Router;
export declare function effortFromAnthropicThinking(thinking: {
    type?: string;
    budget_tokens?: number;
} | null | undefined): ReasoningEffort | undefined;
export interface AnthropicCompatMetadata {
    safeguards?: unknown;
    anthropicBeta?: string;
}
export declare function extractAnthropicCompat(body: Record<string, unknown>, headers: Record<string, string | string[] | undefined>): AnthropicCompatMetadata;
export declare const AUTO_MODE_SAFEGUARD_TYPE = "dangerous_tool_use";
/** True when the request asks the server to run auto mode's tool-call review. */
export declare function requestsAutoModeReview(compat: AnthropicCompatMetadata | undefined): boolean;
/**
 * The `safeguard_results` value to send back, or undefined to omit it (#2011).
 *
 * Upstream results, when a provider sends any, go back unchanged (#1589).
 * Otherwise, when Claude Code asked for the review, the answer is the
 * protocol's own "this server does not run the review" status:
 * `{type: 'dangerous_tool_use', status: {type: 'unsupported'}}`. That is a
 * true statement about this gateway: the routed models are not Anthropic's
 * and no Anthropic review runs here. It is not a verdict. Claude Code reads it
 * as "the API answered unsupported" and checks the session's actions with its
 * own classifier requests, which also come through this gateway. It never
 * marks an action as reviewed.
 */
export declare function safeguardResultsFor(compat: AnthropicCompatMetadata | undefined, upstream: unknown): unknown;
export declare function handleMessages(req: Request, res: Response): Promise<void>;
//# sourceMappingURL=anthropic.d.ts.map