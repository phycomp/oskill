import type { Request, Response, NextFunction } from 'express';
/**
 * Add a missing `/v1` prefix to OpenAI API calls made against the server root
 * (#1913).
 *
 * Clients such as Dyad treat the base URL as the full API root and append
 * `/models` and `/chat/completions` to it. FreeLLMAPI shows the bare origin in
 * several places (the Claude Code quick start, the browser address bar), and
 * a user who pastes it without `/v1` got the dashboard's index.html with a
 * 200 for `GET /models` ("did not return valid JSON") and an HTML 404 for the
 * chat call. Rewriting before any path-scoped middleware runs means the
 * request gets the same body limits, rate limiting and auth as `/v1/...`.
 */
export declare function addMissingV1Prefix(req: Request, _res: Response, next: NextFunction): void;
//# sourceMappingURL=missing-v1.d.ts.map