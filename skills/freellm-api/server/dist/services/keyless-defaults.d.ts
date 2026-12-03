import type { Db } from '../db/types.js';
interface CatalogRows {
    models?: {
        platform: string;
        enabled?: boolean;
    }[];
    embeddings?: {
        platform: string;
        enabled?: boolean;
    }[];
    transcriptionModels?: {
        platform: string;
        enabled?: boolean;
    }[];
    videoModels?: {
        platform: string;
        enabled?: boolean;
    }[];
    searchEngines?: {
        platform: string;
        enabled?: boolean;
    }[];
    decisionModels?: {
        platform: string;
        enabled?: boolean;
    }[];
    specialistTextModels?: {
        platform: string;
        enabled?: boolean;
    }[];
}
/**
 * No-key platforms a catalog document serves. Counts enabled rows only, so a
 * platform the free tier has not reached yet (its rows are still inside the
 * 30-day window) is not in a free catalog at all.
 */
export declare function keylessPlatformsInCatalog(catalog: CatalogRows): string[];
/**
 * Run after every verified catalog fetch. On a new install that has not done so
 * yet, enable the no-key providers this catalog lists; otherwise do nothing.
 * Returns the platforms it enabled.
 */
export declare function applyKeylessDefaults(catalog: CatalogRows, db?: Db): string[];
/**
 * No-key providers the applied catalog offers that this install has not added
 * and has not dismissed: what the Keys page notice counts.
 */
export declare function availableKeylessProviders(db?: Db): {
    platform: string;
    name: string;
}[];
/** "Enable all": add every available no-key provider. Returns what it added. */
export declare function enableAvailableKeylessProviders(db?: Db): string[];
/** Hide the notice for the providers it shows now; a later arrival shows again. */
export declare function dismissAvailableKeylessProviders(db?: Db): void;
export {};
//# sourceMappingURL=keyless-defaults.d.ts.map