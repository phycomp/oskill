import { z } from 'zod';
declare const declarativeConfigSchema: z.ZodObject<{
    admin: z.ZodOptional<z.ZodObject<{
        email: z.ZodString;
        password: z.ZodString;
    }, z.core.$strip>>;
    oidc: z.ZodOptional<z.ZodObject<{
        issuerUrl: z.ZodString;
        clientId: z.ZodString;
        clientSecret: z.ZodOptional<z.ZodString>;
        redirectUri: z.ZodOptional<z.ZodString>;
        scopes: z.ZodOptional<z.ZodString>;
        providerName: z.ZodOptional<z.ZodString>;
        allowedEmails: z.ZodOptional<z.ZodArray<z.ZodString>>;
        allowedGroups: z.ZodOptional<z.ZodArray<z.ZodString>>;
        groupsClaim: z.ZodOptional<z.ZodString>;
        autoProvision: z.ZodOptional<z.ZodBoolean>;
        allowAnyUser: z.ZodOptional<z.ZodBoolean>;
        disablePasswordLogin: z.ZodOptional<z.ZodBoolean>;
        autoRedirect: z.ZodOptional<z.ZodBoolean>;
        requireVerifiedEmail: z.ZodOptional<z.ZodBoolean>;
        postLogoutRedirectUri: z.ZodOptional<z.ZodString>;
    }, z.core.$strict>>;
    license: z.ZodOptional<z.ZodString>;
    keys: z.ZodOptional<z.ZodArray<z.ZodObject<{
        platform: z.ZodString;
        key: z.ZodOptional<z.ZodString>;
        label: z.ZodOptional<z.ZodString>;
        baseUrl: z.ZodOptional<z.ZodString>;
        enabled: z.ZodOptional<z.ZodBoolean>;
    }, z.core.$strip>>>;
    customProviders: z.ZodOptional<z.ZodArray<z.ZodObject<{
        baseUrl: z.ZodString;
        apiKey: z.ZodOptional<z.ZodString>;
        label: z.ZodOptional<z.ZodString>;
        models: z.ZodDefault<z.ZodArray<z.ZodUnion<readonly [z.ZodString, z.ZodObject<{
            model: z.ZodString;
            displayName: z.ZodOptional<z.ZodString>;
            intelligenceRank: z.ZodOptional<z.ZodNumber>;
            speedRank: z.ZodOptional<z.ZodNumber>;
            sizeLabel: z.ZodOptional<z.ZodString>;
            monthlyTokenBudget: z.ZodOptional<z.ZodString>;
            contextWindow: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
            supportsVision: z.ZodOptional<z.ZodBoolean>;
            supportsTools: z.ZodOptional<z.ZodBoolean>;
            fallbackEnabled: z.ZodOptional<z.ZodBoolean>;
        }, z.core.$strip>]>>>;
    }, z.core.$strip>>>;
    models: z.ZodOptional<z.ZodArray<z.ZodObject<{
        platform: z.ZodString;
        modelId: z.ZodString;
        endpoint: z.ZodOptional<z.ZodString>;
        displayName: z.ZodOptional<z.ZodString>;
        intelligenceRank: z.ZodOptional<z.ZodNumber>;
        speedRank: z.ZodOptional<z.ZodNumber>;
        sizeLabel: z.ZodOptional<z.ZodString>;
        rpmLimit: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
        rpdLimit: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
        tpmLimit: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
        tpdLimit: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
        monthlyTokenBudget: z.ZodOptional<z.ZodString>;
        contextWindow: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
        enabled: z.ZodOptional<z.ZodBoolean>;
        supportsVision: z.ZodOptional<z.ZodBoolean>;
        supportsTools: z.ZodOptional<z.ZodBoolean>;
        fallbackEnabled: z.ZodOptional<z.ZodBoolean>;
    }, z.core.$strip>>>;
    fallback: z.ZodOptional<z.ZodArray<z.ZodObject<{
        platform: z.ZodString;
        modelId: z.ZodString;
        endpoint: z.ZodOptional<z.ZodString>;
        priority: z.ZodOptional<z.ZodNumber>;
        enabled: z.ZodOptional<z.ZodBoolean>;
    }, z.core.$strip>>>;
    routing: z.ZodOptional<z.ZodObject<{
        strategy: z.ZodEnum<{
            custom: "custom";
            decision: "decision";
            balanced: "balanced";
            priority: "priority";
            smartest: "smartest";
            fastest: "fastest";
            reliable: "reliable";
        }>;
        weights: z.ZodOptional<z.ZodObject<{
            reliability: z.ZodNumber;
            speed: z.ZodNumber;
            intelligence: z.ZodNumber;
        }, z.core.$strip>>;
        keySelectionStrategy: z.ZodOptional<z.ZodEnum<{
            auto: "auto";
            "least-remaining": "least-remaining";
            "round-robin": "round-robin";
        }>>;
    }, z.core.$strip>>;
}, z.core.$strict>;
export type DeclarativeConfig = z.infer<typeof declarativeConfigSchema>;
export interface DeclarativeConfigResult {
    applied: boolean;
    source?: string;
    /** True when the `admin` entry created the first dashboard account. */
    admin: boolean;
    /** True when an `oidc` block configured OIDC dashboard sign-in. */
    oidc?: boolean;
    /** True when a `license` entry was handed to background activation. */
    license: boolean;
    keys: number;
    customModels: number;
    models: number;
    fallback: number;
    routing: boolean;
    /** Per-entry problems that were degraded to a skip instead of failing the apply (#600). */
    warnings: string[];
}
export declare function applyDeclarativeConfig(input: unknown, source?: string): DeclarativeConfigResult;
/**
 * Activate a Premium license key from declarative config. Idempotent across
 * boots: a stored key identical to the configured one short-circuits before
 * any network call, while a different key re-activates (rotation). Exported
 * for tests.
 */
export declare function activateConfiguredLicense(key: string): Promise<void>;
export declare function applyDeclarativeConfigFromEnv(): DeclarativeConfigResult;
export {};
//# sourceMappingURL=declarative-config.d.ts.map