export declare function tanodEmbed(model: string, inputs: string[], dims: number): Promise<{
    vectors: number[][];
    inputTokens: number | null;
}>;
export declare function tanodLabels(text: string, labels: string[], instructions: string, signal?: AbortSignal): Promise<Map<string, number>>;
export declare function tanodTranslate(input: string, source: string, target: string, signal?: AbortSignal): Promise<string>;
export declare const tanodStatus: (e: unknown) => number;
//# sourceMappingURL=tanod.d.ts.map