import { z } from 'zod';
export declare const filterRuleSchema: z.ZodObject<{
    id: z.ZodString;
    version: z.ZodDefault<z.ZodNumber>;
    detect: z.ZodObject<{
        toolNames: z.ZodDefault<z.ZodArray<z.ZodString>>;
        content: z.ZodDefault<z.ZodArray<z.ZodString>>;
    }, z.core.$strip>;
    stripAnsi: z.ZodDefault<z.ZodBoolean>;
    dropLines: z.ZodDefault<z.ZodArray<z.ZodObject<{
        pattern: z.ZodString;
        unless: z.ZodOptional<z.ZodString>;
    }, z.core.$strip>>>;
    keepLines: z.ZodDefault<z.ZodArray<z.ZodString>>;
    collapseRuns: z.ZodOptional<z.ZodObject<{
        min: z.ZodDefault<z.ZodNumber>;
    }, z.core.$strip>>;
    headTail: z.ZodDefault<z.ZodBoolean>;
    maxChars: z.ZodOptional<z.ZodNumber>;
}, z.core.$strip>;
export type ToolFilterRule = z.infer<typeof filterRuleSchema>;
export declare const BUILTIN_FILTERS: ToolFilterRule[];
//# sourceMappingURL=filter-definitions.d.ts.map