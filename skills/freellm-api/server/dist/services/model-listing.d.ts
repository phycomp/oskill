export interface NormalizedModel {
    id: string;
    name: string;
    ownedBy: string;
    available: number;
    enabled: number;
    contextWindow: number | null;
    intel: number;
    platforms: string[];
    supportsTools: boolean;
    supportsVision: boolean;
    executionStatus: 'ready' | 'needsKey' | 'exhausted';
    dbIds: number[];
}
export interface ModelListing {
    models: NormalizedModel[];
    autoContextWindow: number | null;
}
export declare const MODELS_READY_ONLY_SETTING = "models_ready_only_default";
export declare function isModelsReadyOnlyDefault(): boolean;
export declare function setModelsReadyOnlyDefault(on: boolean): boolean;
export declare function wantsReadyOnlyListing(query: Record<string, unknown>): boolean;
/**
 * Readiness exactly as the router sees it, for the ready-only default (#2051).
 * Returns `isReady(entry)` for catalog entries and `chainReady(chain)` for the
 * router entries (`auto`, `fusion`, `auto:<chain>`), with per-model results
 * cached for the duration of one listing.
 *
 * Beyond `executionStatus === 'ready'`, a catalog entry also needs a member
 * that is not retired upstream with its switch off: the row stays enabled so
 * the dashboard can show its "Retired" badge, but no selector will dispatch to
 * it (retiredUpstreamSwitchedOffSql), so listing it as ready would offer a
 * model every request to which falls through to something else.
 */
export declare function readyNowFilter(): {
    isReady: (entry: NormalizedModel) => boolean;
    chainReady: (chain: ReadonlyArray<{
        model_db_id: number;
        enabled: number | boolean;
    }>) => boolean;
};
/**
 * The context window to ADVERTISE for an entry the router can serve from
 * several models (auto, fusion, a named chain, a unify group): the largest
 * window that most of those models hold, i.e. the upper median, not the max.
 * Clients size their context to this number (OpenClaw compacts against it),
 * and advertising the single biggest window meant one 1M model made `auto`
 * claim 1M, so sessions grew until every request carried 500k+ tokens that
 * most of the pool rejects (#1717). Larger requests still route: the router's
 * size gates send them to the models that can hold them.
 */
/**
 * The window a client may actually fill: the raw window divided by the
 * router's CONTEXT_WINDOW_SAFETY_FACTOR. The router only accepts a request
 * whose estimated size times that factor fits the raw window
 * (fitsContextWindow), so advertising the raw number let clients like OpenCode
 * grow their history to sizes the router then turned away with a context
 * overflow. Every listing (OpenAI, Anthropic, Gemini, Ollama, MCP, Codex) reads
 * windows from here, so they all advertise what a request can really use.
 */
export declare function advertisedContextWindow(raw: number | null | undefined): number | null;
export declare function servableContextWindow(windows: readonly (number | null | undefined)[]): number | null;
/**
 * The largest prompt `auto` can serve for a tool-calling request (#2122,
 * #2087): the biggest advertised window among the active chain's enabled,
 * tool-capable models that have a routable key and pass the operator's
 * context floor, each capped by its per-minute token limit (the router skips a
 * model whose TPM cannot hold the request). Coding agents are the readers and
 * always send tools, so a model the router would skip for tools never counts.
 * This is NOT what `auto` advertises as `context_window` (#1717 chose the
 * upper median, so sessions stay where most of the pool can serve them); it
 * is the opt-in ceiling a client may size to when the user asks for the
 * largest window (`freellmapi setup-claude --context-window max`). Null when
 * nothing qualifies.
 */
export declare function autoMaxContextWindow(): number | null;
export declare function buildModelListing(): ModelListing;
//# sourceMappingURL=model-listing.d.ts.map