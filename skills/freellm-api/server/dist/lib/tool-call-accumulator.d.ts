export interface ToolCallAcc {
    id?: string;
    name: string;
    args: string;
}
export interface ToolCallDelta {
    index?: number | null;
    id?: string | null;
    function?: {
        name?: string | null;
        arguments?: string | null;
    } | null;
}
export declare class ToolCallAccumulator {
    private readonly accs;
    private readonly idKey;
    private nextSyntheticKey;
    private lastOpenKey;
    /** True once any tool_call delta frame arrived. */
    sawDeltas: boolean;
    /** Process one entry of a delta's tool_calls array. */
    add(tc: ToolCallDelta): void;
    /** Accumulated calls, ordered by key (provider indexes, then array order). */
    entries(): ToolCallAcc[];
    /** Same calls as entries() — alias for the previous Map.values() call sites. */
    values(): ToolCallAcc[];
}
//# sourceMappingURL=tool-call-accumulator.d.ts.map