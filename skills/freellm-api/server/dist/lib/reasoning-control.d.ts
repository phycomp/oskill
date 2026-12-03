import { type ReasoningControl, type ReasoningControlEffort } from './gemini-thinking.js';
export type { ReasoningControl, ReasoningControlEffort };
/**
 * The reasoning controls this model is known to honor, or undefined when it
 * is not known to honor any (the caller must then send no reasoning fields).
 */
export declare function reasoningControlFor(platform: string, modelId: string): ReasoningControl | undefined;
//# sourceMappingURL=reasoning-control.d.ts.map