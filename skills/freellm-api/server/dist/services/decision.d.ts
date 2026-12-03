export declare const DECISION_MODALITY = "decision";
export declare const DECISION_QUESTION_TYPES: readonly ["choice", "noul", "score"];
export type DecisionQuestionType = (typeof DECISION_QUESTION_TYPES)[number];
export interface DecisionQuestion {
    type: DecisionQuestionType;
    instructions: unknown;
    criteria?: unknown;
}
export interface DecisionRequest {
    state: unknown;
    questions: Record<string, DecisionQuestion>;
}
export interface ExtractionRequest {
    state: string;
    fields: Record<string, {
        type: 'text' | 'number';
        instructions?: string;
        decimals?: number;
        unit?: string;
    }>;
    questions?: never;
}
export declare const CLAIRIC_MODEL = "@cf/cloudflare/clairic";
export declare const isClairic: (id?: string) => boolean;
export interface DecisionResponse {
    /** The decision model that answered (its catalog id). */
    model: string;
    provider: string;
    answers: Record<string, unknown>;
    usage: {
        input_tokens: number;
        output_tokens: number;
    };
    modelVersion?: string;
    truncated?: boolean;
}
export declare class DecisionError extends Error {
    status: number;
    code?: string | undefined;
    retryAfterMs?: number | undefined;
    constructor(message: string, status: number, code?: string | undefined, retryAfterMs?: number | undefined);
}
export interface DecisionOptions {
    /** A decision model id, or 'auto' / undefined for the first one that works. */
    model?: string;
    /** Pin one row of the decision registry (the dashboard's per-card Test). Two
     *  rows can share a model id — a custom relay next to its catalog entry — and
     *  `model` would try both, so a test could pass on a row nobody clicked. */
    rowId?: number;
    signal?: AbortSignal;
    /** Overrides the request-scoped client agent (tests, internal callers). */
    clientAgent?: string | null;
    /** With 'auto', leave these platforms out of the chain. Decision routing
     *  (#1354) asks once per chat turn, which BeatAPI's free 1 request/minute
     *  cannot keep up with. A pinned model is never skipped. */
    skipPlatforms?: ReadonlySet<string>;
}
export declare const CUSTOM_DECISION_FORMATS: readonly ["decide", "systemone"];
export type CustomDecisionFormat = (typeof CUSTOM_DECISION_FORMATS)[number];
/** A stored format; NULL and unknown values read as 'decide'. */
export declare function customDecisionFormatOf(raw: string | null | undefined): CustomDecisionFormat;
/** Error code of a custom endpoint that answered, but not in its format. */
export declare const DECISION_FORMAT_MISMATCH = "decision_format_mismatch";
/** Platforms with a decision adapter. catalog-sync gates decisionModels rows
 *  on this, the way SEARCH_ENGINE_PLATFORMS gates search rows. */
export declare const DECISION_PLATFORMS: Set<string>;
/** Catalog-only decision platforms. Custom rows are user-registered, not
 *  catalog rows, so catalog-sync must never insert or prune them — the same
 *  exclusion SEARCH_ENGINE_PLATFORMS applies to custom search relays. */
export declare const CATALOG_DECISION_PLATFORMS: Set<string>;
/** True when at least one enabled decision model has a usable key. A custom
 *  row is bound to its own endpoint key (like search's custom relays), not to
 *  any key of platform 'custom', so it checks that key specifically. */
export declare function decisionsAvailable(): boolean;
/** Test seam: forget every verified configuration, as a restart would. */
export declare function clearVerifiedDecisionProbes(): void;
export type CustomDecisionProbe = {
    checked: false;
} | {
    checked: true;
    error: string | null;
    decisionOnly: boolean;
};
/**
 * Probe the decision route of one custom endpoint key. `checked: false` means
 * there was nothing to probe or the result says nothing about the format
 * (no decision rows, a configuration already verified, a transport error,
 * a 429): the
 * caller keeps its /models verdict. `error` is null when the endpoint answered
 * a valid decision. `decisionOnly` says whether the endpoint serves anything
 * but decisions, so the caller can leave a chat endpoint's status alone.
 */
export declare function probeCustomDecisionEndpoint(keyId: number, apiKey: string, baseUrl: string | null): Promise<CustomDecisionProbe>;
export declare function runDecision(body: DecisionRequest | ExtractionRequest, opts?: DecisionOptions): Promise<DecisionResponse>;
export declare function decisionRetryAfterSec(err: DecisionError): number | undefined;
export interface DecisionModelView {
    id: number;
    platform: string;
    modelId: string;
    displayName: string;
    priority: number;
    enabled: boolean;
    quotaLabel: string;
    contextWindow: number | null;
    keyCount: number;
    healthyKeyCount: number;
    decisionsThisMonth: number;
    /** Custom rows: the endpoint's wire format (#2148). Null for catalog rows. */
    decisionFormat: CustomDecisionFormat | null;
}
export declare function listDecisionModels(): DecisionModelView[];
/** Turn a decision model on or off. False when the id is not a decision model. */
export declare function setDecisionModelEnabled(id: number, enabled: boolean): boolean;
//# sourceMappingURL=decision.d.ts.map