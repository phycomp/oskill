import express from 'express';
import type { Config } from './lib/config.js';
export declare const INLINE_BOOTSTRAP_SHA = "'sha256-4Mz/yZAENQGlTAAeE1WqXruXCripvlvl0s+Q9S1VS4A='";
/** Compression filter for /api: never touch streaming responses. */
export declare function apiCompressionFilter(req: express.Request, res: express.Response): boolean;
export declare function createApp(config?: Config): import("express-serve-static-core").Express;
//# sourceMappingURL=app.d.ts.map