export declare function isRetryableError(err: any): boolean;
/**
 * HTTP 405 (Method Not Allowed) from an upstream chat endpoint: the relay or
 * the gateway in front of it refused the POST itself — a login page, a WAF, a
 * wrong base path, an HTML error page. Distinct from a bad request: the payload
 * was never judged, so another candidate can serve the same request. Adapters
 * that attach `status` (providerHttpError) are matched structurally; the text
 * rules cover adapters that only format the number into the message.
 */
export declare function isMethodNotAllowedError(err: any): boolean;
/** True when the error — or anything in its bounded cause chain — is a
 * transient network transport failure: a reset, dropped, refused or timed-out
 * socket, a failed TLS handshake, or an undici transport code. */
export declare function isTransportError(err: any): boolean;
/** True when the error says the provider's HOST could not be reached or
 *  dropped the connection (reset, refused, DNS, TLS handshake), as opposed to
 *  a model being slow. Never true for a response with an HTTP status, or for
 *  the gateway's own aborts. */
export declare function isHostConnectionError(err: any): boolean;
export declare function isRateLimitSignal(err: any): boolean;
export declare const TIMEOUT_ERROR_MARKERS: readonly ["timeout", "stalled", "etimedout", "aborted"];
/** True when an error message reads as a timeout. Expects raw text; caller need
 * not lowercase it. */
export declare function isTimeoutErrorText(message: unknown): boolean;
export declare function newClientAbortError(): Error;
/** True when an error is (or wraps) the client-disconnect abort above. The
 * structured marker is the primary signal; `cause` is checked because some
 * transports re-wrap the abort reason, and the message substring is the last
 * resort for errors that were stringified across a boundary. */
export declare function isClientAbortError(err: any): boolean;
export declare function newHedgeAbortError(): Error;
/** True when an error is (or wraps) the time-budget hedge abort above. */
export declare function isHedgeAbortError(err: any): boolean;
/** True for any fetch-abort rejection surfacing out of a body read — the
 * per-attempt timeout ('request'-bounds deadline in fetchWithTimeout), an
 * AbortSignal.timeout, or the client disconnect above. Adapters that wrap
 * res.json() in a diagnostic catch (openai-compat's non-JSON-body split) must
 * rethrow these instead of classifying them as a malformed provider body. */
export declare function isAbortLikeError(err: any): boolean;
export declare function isKeyAuthError(err: any): boolean;
export declare function isDailyQuotaExhaustedError(err: any): boolean;
export declare function isProviderDegradedError(err: any): boolean;
export declare function isModelScopedOverloadError(err: any): boolean;
export declare function isProviderLevelError(err: any): boolean;
export declare function isProviderMomentFailure(err: any): boolean;
export declare function isInBandQuotaNotice(text: unknown): boolean;
export declare function isUpstreamClassificationOutput(text: unknown, platform?: string): boolean;
export declare function isProviderBadRequestError(err: any): boolean;
export declare function isContextTooLargeError(err: any): boolean;
export declare function isPaymentRequiredError(err: any): boolean;
export declare function isModelNotFoundError(err: any): boolean;
export declare function isAccountSuspendedError(err: any): boolean;
export declare function isModelAccessForbiddenError(err: any): boolean;
export type ModelRetirementConfidence = 'definitive' | 'probable';
export declare function modelRetirementSignal(err: any): ModelRetirementConfidence | null;
export declare function isStreamTruncatedError(err: any): boolean;
//# sourceMappingURL=error-classify.d.ts.map