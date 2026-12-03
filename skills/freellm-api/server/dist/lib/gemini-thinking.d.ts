import type { ReasoningEffort } from './sampling-params.js';
/** The effort levels the Playground offers ('minimal' is not one of them). */
export type ReasoningControlEffort = Extract<ReasoningEffort, 'none' | 'low' | 'medium' | 'high'>;
export interface ReasoningControl {
    /** Efforts this model accepts, weakest first. 'none' only when thinking
     *  can really be switched off. */
    efforts: ReasoningControlEffort[];
    /** Present when an exact thinking-token budget is honored; the range the
     *  model accepts for a non-zero budget. */
    thinkingBudget?: {
        min: number;
        max: number;
    };
}
/** The controls a Gemini model is known to honor, or undefined. */
export declare function geminiReasoningControl(modelId: string): ReasoningControl | undefined;
/**
 * The thinking budget to send for a client-supplied `reasoning.max_tokens`.
 * API clients built for other gateways send arbitrary values here, and Gemini
 * answers an out-of-range budget with a 400, so the value is fitted to the
 * model: ignored (undefined) when the model has no known budget range, 0 only
 * when the model can switch thinking off, otherwise clamped into the range.
 */
export declare function fitGeminiThinkingBudget(modelId: string, budget: number): number | undefined;
//# sourceMappingURL=gemini-thinking.d.ts.map