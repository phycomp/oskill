import type { CatalogModel, ContextWindowChoice } from './types.js';
export interface ResolvedModel {
    id: string;
    /** Context window in tokens, or undefined when the catalog does not publish
     *  one. Undefined is a fact — an unpublished window is not the same as a
     *  known 128k, and callers must not invent one. */
    contextWindow?: number;
    /** The catalog lists this model but it is not currently servable. */
    unavailable: boolean;
}
export declare class UnknownModelError extends Error {
}
export declare function contextWindowOf(model: CatalogModel): number | undefined;
/**
 * The window to size a client to (#2122, #2087). By default the advertised
 * context_window: for `auto` that is the window most of the pool holds
 * (#1717), so a session stays where many models can serve it. `max` asks for
 * the largest window the gateway can still serve this model at — for `auto`
 * its max_context_window, the biggest tool-capable model with a key — and a
 * number is taken as given.
 */
export declare function chosenContextWindow(model: CatalogModel, choice?: ContextWindowChoice): number | undefined;
/** Parse `--context-window`: `max`, a token count, or a count with a k/m
 *  suffix (`200k`, `1m`). */
export declare function parseContextWindow(value: string): ContextWindowChoice;
/**
 * The launcher's default when the caller did not pin one: the first servable
 * concrete model, falling back to `auto`.
 *
 * Deliberately NOT the same default as the setup generators, which prefer
 * `auto`. A generated config file is long-lived and should let the router
 * choose per request; a launch pins one id into ANTHROPIC_MODEL for the whole
 * session, and naming a concrete model there is what makes the session's model
 * visible and reproducible. Unifying the two silently changes what
 * `freellmapi launch` runs.
 */
export declare function defaultModelId(models: CatalogModel[]): string;
/**
 * Resolve the model a launcher should pin.
 *
 * `available` is the filtered roster the CLI already fetches; `full` is the
 * unfiltered one. Pass the same array twice only when the unfiltered roster
 * could not be fetched — the caller then loses the ability to distinguish an
 * unknown id from an unavailable one, which is exactly the ambiguity this
 * function exists to remove.
 */
export declare function resolveLaunchModel(requested: string | undefined, available: CatalogModel[], full?: CatalogModel[], window?: ContextWindowChoice): ResolvedModel;
