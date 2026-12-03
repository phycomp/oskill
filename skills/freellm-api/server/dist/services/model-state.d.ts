import type { Db } from '../db/types.js';
export type CatalogModelKind = 'chat' | 'media';
export interface ModelOverridePatch {
    displayName?: string;
    intelligenceRank?: number;
    speedRank?: number;
    sizeLabel?: string;
    rpmLimit?: number | null;
    rpdLimit?: number | null;
    tpmLimit?: number | null;
    tpdLimit?: number | null;
    monthlyTokenBudget?: string;
    contextWindow?: number | null;
    supportsVision?: boolean;
    supportsTools?: boolean;
    enabled?: boolean;
}
type StoredOverrides = Partial<ModelOverridePatch>;
/** Called after catalog metadata is written, before local overrides are applied. */
export declare function refreshModelOverrideBaselines(db: Db, platform: string, modelId: string): void;
/**
 * The fields a stored overrides blob actually overrides, for callers that
 * already selected `model_overrides.overrides_json` alongside the model row.
 * The dashboard uses this to mark individual inputs as locally overridden
 * instead of flagging the whole model (#551).
 */
export declare function overriddenFieldNames(overridesJson: string | null | undefined): Array<keyof ModelOverridePatch>;
export declare function isCatalogManagedModel(row: {
    platform: string;
    key_id?: number | null;
    source?: string;
}): boolean;
export type CatalogTombstoneSource = 'user' | 'upstream_eol';
export interface CatalogModelTombstone {
    source: CatalogTombstoneSource;
    reason: string | null;
    createdAt: string;
}
export declare function getCatalogModelTombstone(db: Db, kind: CatalogModelKind, platform: string, modelId: string): CatalogModelTombstone | undefined;
/**
 * True only for models the USER deleted — the "keep it deleted" contract every
 * caller here means. An upstream-retirement tombstone deliberately does NOT
 * count: those models stay in the catalog's write path so a refreshed catalog
 * can reinstate them (see reinstateUpstreamRetiredCatalogModel).
 */
export declare function isCatalogModelTombstoned(db: Db, kind: CatalogModelKind, platform: string, modelId: string): boolean;
/**
 * SQL condition, true for a `models` row (aliased `alias`) that the provider
 * retired upstream (#634) and whose routing switch is still off.
 *
 * Retirement leaves `models.enabled = 1` so the dashboard keeps listing the row
 * with its "Retired" badge, and switches off only the chain entries. The switch
 * is therefore the source of truth: while it is off, no selector may pick the
 * model (auto, explicit id, unify group, fusion, pin); once the user switches it
 * back on, every selector honours that until the provider answers 410 again,
 * which switches it off again (retireCatalogModelUpstream). The switch is the
 * active chain's own entry (`profile_models` when a chain is active, falling
 * back to `fallback_config`, as the global-sort chain reads it); a missing
 * entry counts as off. User-owned rows are never catalog-retired (#2142).
 */
export declare function retiredUpstreamSwitchedOffSql(profileId: number | null, alias?: string): string;
export declare function recordCatalogModelTombstone(db: Db, kind: CatalogModelKind, platform: string, modelId: string, options?: {
    source?: CatalogTombstoneSource;
    reason?: string | null;
}): void;
/**
 * Auto-disable a catalog model the provider reports as permanently retired
 * (issue #634). Deliberately NOT a delete: the row stays visible in the
 * dashboard, tagged with the upstream wording, and the user can flip it back on
 * if they disagree. Turning off the chain entries (and every profile's copy) is
 * exactly what the dashboard's own switch does; with the tombstone present, that
 * switch being off keeps the model out of every selector, including explicit
 * model ids and fusion panels (see retiredUpstreamSwitchedOffSql, #2142).
 *
 * When the model is already retired upstream, the switch is turned off again:
 * the provider still answers 410, so a user re-enable, or the state an older
 * build left behind (tombstone written, switch still on), must not keep
 * routing to it. The original tombstone and its reason are kept. A user-delete
 * tombstone is left alone.
 *
 * Returns true when this call performed the retirement (false when it was
 * already retired, or the user had deleted the model outright).
 */
export declare function retireCatalogModelUpstream(db: Db, modelDbId: number, platform: string, modelId: string, reason: string): boolean;
/**
 * Lift an upstream retirement: a catalog that still lists the model — and lists
 * it enabled — is newer and better evidence than one provider's 404. Returns
 * true when a retirement was actually lifted.
 */
export declare function reinstateUpstreamRetiredCatalogModel(db: Db, platform: string, modelId: string): boolean;
export declare function clearCatalogModelTombstone(db: Db, kind: CatalogModelKind, platform: string, modelId: string): void;
export declare function upsertModelOverrides(db: Db, platform: string, modelId: string, patch: ModelOverridePatch, options?: {
    baselineRow?: Record<string, unknown>;
}): StoredOverrides;
export declare function getModelOverrides(db: Db, platform: string, modelId: string): StoredOverrides;
/**
 * Every model whose stored overrides pin ONE given field, as a set of
 * "platform:model_id" keys. One query over a table that only ever holds the
 * models a user has actually touched, so callers that need "is this field
 * user-owned?" for a whole catalog don't do it per model.
 *
 * Note it keys off the field, not the row: a user who renamed a model has an
 * override row but has said nothing about its speed_rank, so a derived value
 * may still fill that column (#619).
 */
export declare function modelsWithOverriddenField(db: Db, field: keyof ModelOverridePatch): Set<string>;
export declare function applyModelOverrides(db: Db, platform: string, modelId: string): boolean;
export declare function applyAllModelOverrides(db: Db): number;
export declare function deleteTombstonedCatalogModels(db: Db): number;
export {};
//# sourceMappingURL=model-state.d.ts.map