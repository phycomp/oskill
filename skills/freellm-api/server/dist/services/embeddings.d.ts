import type { Db } from '../db/types.js';
export interface EmbeddingModelRow {
    id: number;
    family: string;
    platform: string;
    model_id: string;
    display_name: string;
    dimensions: number;
    max_input_tokens: number | null;
    priority: number;
    enabled: number;
    quota_label: string;
    key_id: number | null;
    /** 'query' | 'passage' for a custom model registered against an asymmetric
     *  endpoint (NVIDIA Nemotron 3.5); null means "send no input_type", which is
     *  what every symmetric model wants. */
    input_type: string | null;
    /** Per-model rate-limit windows, mirroring the chat `models` table. NULL
     *  means "no opinion" — the window is not enforced for this row, which is
     *  how every row behaved before the columns existed. */
    rpm_limit: number | null;
    rpd_limit: number | null;
    tpm_limit: number | null;
    tpd_limit: number | null;
}
/** The `input_type` hint an asymmetric embedding endpoint needs.
 *
 *  NVIDIA's Nemotron 3.5 family is asymmetric: the "query" side and the
 *  "passage" side live in different vector spaces, and the provider refuses to
 *  guess — a request without `input_type` comes back 400. Symmetric models
 *  (bge-m3, text-embedding-3-*) want no `input_type` at all, so this stays
 *  optional everywhere. */
export type EmbeddingInputType = 'query' | 'passage';
/** Narrow a stored/parsed input_type to the two values the wire contract
 *  defines. The column is TEXT, so a hand-edited row could hold anything; an
 *  unrecognised value is treated as "no opinion" rather than forwarded, since
 *  a bogus input_type is as fatal upstream as a missing one. */
export declare function asEmbeddingInputType(value: string | null | undefined): EmbeddingInputType | null;
/**
 * The ledger key an embedding model's rate-limit windows are counted under.
 *
 * `rate_limit_usage` is keyed on (platform, model_id, key_id) and is SHARED by
 * every surface that spends provider quota: chat models (the `models` table)
 * and embedding models (the separate `embedding_models` table) both write into
 * it. Checked against the baseline migration data when this was written: 108
 * chat rows and 10 embedding rows, with ZERO overlap on model_id — neither bare
 * nor within one platform — so no window is shared today, and `platform` in the
 * key keeps ids on different providers apart for free.
 *
 * That is a property of today's DATA, not of the schema. An operator can
 * register one custom endpoint model for chat and for embeddings under the same
 * id on the same key, and a future provider could expose a single model id
 * through both surfaces. Sharing a counter would compare one count against two
 * DIFFERENT limit sets (chat's `models.rpm_limit` and the embedding row's
 * `rpm_limit`), so each surface would be throttled by the other's traffic.
 * Namespacing the embedding side makes that collision impossible rather than
 * merely unlikely.
 *
 * The provider-ACCOUNT gates are deliberately not namespaced: canUseProviderMinute
 * and the provider daily caps count by (platform, key_id) only, so chat and
 * embedding traffic still draw from one account-wide budget — which is exactly
 * why the embeddings path has to record usage at all.
 *
 * Exported so the catalogue/dashboard surfaces read the same key instead of
 * re-deriving it.
 */
export declare function embeddingRateLimitModelId(modelId: string): string;
export interface EmbeddingsResult {
    family: string;
    platform: string;
    modelId: string;
    dimensions: number;
    vectors: number[][];
    inputTokens: number;
}
export declare class EmbeddingsError extends Error {
    status: number;
    code?: string;
    /** Back-off the upstream provider stated (`Retry-After` header or a
     *  retry-delay field in the error body), in milliseconds. Kept separate from
     *  the message so the route can answer the client with a real Retry-After
     *  instead of a bare 429, the same way the chat router benches keys. */
    retryAfterMs?: number;
    constructor(message: string, status: number, code?: string, retryAfterMs?: number);
}
export declare function listEmbeddingModels(): EmbeddingModelRow[];
export declare function getDefaultFamily(): string;
/** Map the request's `model` to a family: 'auto'/empty → default; a family
 * name → itself; a provider-specific model id → its family. */
export declare function resolveFamily(model: string | undefined): string | null;
/** Provider adapters that can safely receive catalog-managed embedding rows. */
export declare const EMBEDDING_PLATFORMS: Set<string>;
/** Probe a custom endpoint for its vector width.
 *
 *  `inputType` is forwarded verbatim: an asymmetric endpoint (NVIDIA Nemotron
 *  3.5) rejects a probe that carries no `input_type` with 400, so the probe
 *  has to speak the same contract the request path will speak. Omitting it
 *  keeps the body byte-identical to the symmetric case. */
export declare function probeEmbeddingDimensions(baseUrl: string, key: string, modelId: string, inputType?: EmbeddingInputType | null): Promise<number>;
export interface CustomEmbeddingRegistration {
    keyId: number;
    modelId: string;
    displayName: string | null;
    family: string;
    dimensions: number;
    maxInputTokens: number | null;
    quotaLabel: string;
    /** 'query' | 'passage' for an endpoint that requires one (NVIDIA Nemotron
     *  3.5 and friends).
     *
     *  Tri-state, because "the caller has no opinion" and "the caller says send
     *  no input_type" are different answers:
     *    undefined — no opinion: keep whatever is on record. Every caller that
     *                predates this field (the bulk key importer included) lands
     *                here, and none of them may clear a choice that is what
     *                makes an asymmetric endpoint answer at all.
     *    null      — send no input_type: the endpoint is symmetric. Clears a
     *                stored value.
     *    a value   — send that input_type. */
    inputType?: EmbeddingInputType | null;
    /** Optional per-model windows. `undefined` means the caller has no opinion
     *  (the bulk key importer, for instance, never collects them) and leaves an
     *  existing row's value alone; `null` explicitly clears it to "unlimited". */
    rpmLimit?: number | null;
    rpdLimit?: number | null;
    tpmLimit?: number | null;
    tpdLimit?: number | null;
}
/**
 * Upsert one custom embedding model bound to an endpoint credential — the
 * shared write path behind POST /api/embeddings/custom and the bulk key
 * importer (#382). Throws EmbeddingsError(400) when the family already exists
 * at a different dimension: vectors from mismatched spaces must never mix, so
 * the caller has to pick a new family name instead.
 */
export declare function registerCustomEmbeddingModel(db: Db, reg: CustomEmbeddingRegistration): {
    modelDbId: number;
    created: boolean;
};
/** Embed `inputs` via the family's provider chain, failing over within the
 * family on any provider error. Throws EmbeddingsError when the chain is dry.
 *
 * `dimensions` (optional): client-supplied output-dimension override forwarded to
 * providers that support MRL truncation (NVIDIA NeMo NIM, Google Gemini Embedding,
 * OpenAI text-embedding-3-*). Providers that ignore the field see an identical
 * request body. The override is independent of the model's native dimension — the
 * family registry still pins the canonical dimension, this just lets callers ask
 * for a smaller vector at the cost of some accuracy. */
export declare function runEmbeddings(model: string | undefined, inputs: string[], dimensions?: number): Promise<EmbeddingsResult>;
/** Whole seconds the client should wait before retrying an embeddings request:
 *  the soonest upstream back-off when the whole chain was rate limited, else the
 *  monthly-budget reset for a local quota block. Undefined means the caller
 *  shouldn't set the header. */
export declare function embeddingsRetryAfterSec(err: EmbeddingsError): number | undefined;
//# sourceMappingURL=embeddings.d.ts.map