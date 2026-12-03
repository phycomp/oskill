/**
 * Convert OpenAI-shaped catalog entries (the rows behind GET /v1/models) into a
 * Codex catalog. Entries without a known context window are skipped rather than
 * given an invented one. `visionById` says which catalog ids accept images;
 * ids it does not know (auto, fusion, named chains) keep Codex's default of
 * text + image, since the router steers image requests to vision models.
 */
export declare function buildCodexCatalog(entries: Array<Record<string, unknown>>, visionById?: ReadonlyMap<string, boolean>): {
    models: Array<Record<string, unknown>>;
};
//# sourceMappingURL=codex-catalog.d.ts.map