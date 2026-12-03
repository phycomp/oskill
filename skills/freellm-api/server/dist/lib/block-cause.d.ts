import type { AttemptRecord } from './fallback-loop.js';
export type BaseBlockCause = 'cooldown' | 'provider_limit' | 'key_quota' | 'chain_exhausted';
export type BlockCause = 'vision_quota_exhausted' | BaseBlockCause;
export interface BlockCauseResult {
    cause: BlockCause;
    detail?: BaseBlockCause;
}
export declare function baseBlockCause(diag: readonly string[], attempts: readonly AttemptRecord[]): BaseBlockCause;
export declare function blockCause(input: {
    status: number;
    requireVision: boolean;
    diag?: readonly string[];
    attempts: readonly AttemptRecord[];
}): BlockCauseResult | undefined;
//# sourceMappingURL=block-cause.d.ts.map