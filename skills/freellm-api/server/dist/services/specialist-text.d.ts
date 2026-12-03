import type { Request, Response } from 'express';
export declare const specialistTask: (id: string, platform?: string) => string | undefined;
export interface SpecialistRow {
    platform: string;
    modelId: string;
    task: string;
    displayName: string;
    enabled: boolean;
    quotaLabel?: string;
}
export declare function listSpecialists(): {
    id: string;
    platform: string;
    task: string;
}[];
export declare function serveSpecialist(task: 'translation' | 'summarization', req: Request, res: Response): Promise<void>;
//# sourceMappingURL=specialist-text.d.ts.map