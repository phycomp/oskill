export declare function parseBudget(s: string): number;
export declare function effectiveMonthlyBudget(m: {
    monthly_token_budget?: string | null;
    tpd_limit?: number | null;
}): number;
export declare function normalizeBudgetInput(raw: string | undefined | null): string | null;
export declare const BUDGET_INPUT_ERROR = "monthlyTokenBudget must be a token count such as 30M, 500K/day or 30000000";
export declare function monthlyBudgetScore(m: {
    monthly_token_budget: string;
    tpd_limit: number | null;
}): number;
//# sourceMappingURL=budget.d.ts.map