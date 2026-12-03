export interface ReservedProviderCredential {
    id: number;
    key: string;
    baseUrl: string | null;
    release: () => void;
}
/** Extra gates a caller can switch on for its own surface. */
export interface ProviderCredentialOptions {
    /**
     * Apply the provider-ACCOUNT-wide per-minute request cap
     * (canUseProviderMinute) while choosing a key.
     *
     * The chat router always applies it (services/router.ts): NVIDIA NIM meters
     * ~40 requests/minute across the WHOLE account, so every model on that
     * account draws from one bucket and a model row with a NULL rpm_limit would
     * otherwise sail past it. Embeddings traffic shares the same account, so it
     * has to honour the same cap — otherwise an embedding family keeps
     * dispatching until the provider answers 429.
     *
     * Off by default: only surfaces whose traffic really shares the provider
     * account budget with chat opt in.
     */
    providerMinuteCap?: boolean;
}
/** Select and reserve a credential for the independent embeddings/media routers.
 * Bound custom models use only keys from their endpoint; ordinary providers may
 * use any healthy key with room in its budget. Callers release after logging. */
export declare function reserveProviderCredential(row: {
    platform: string;
    key_id: number | null;
    model_id?: string;
}, estimatedTokens: number, skip?: (keyId: number) => boolean, options?: ProviderCredentialOptions): {
    credential: ReservedProviderCredential | null;
    budgetBlocked: boolean;
    cooldownBlocked: boolean;
    cooldownRetryAfterMs?: number;
    /** True when at least one candidate key was skipped because the provider
     *  account had spent its shared per-minute request budget. */
    providerMinuteBlocked: boolean;
};
//# sourceMappingURL=provider-credential.d.ts.map