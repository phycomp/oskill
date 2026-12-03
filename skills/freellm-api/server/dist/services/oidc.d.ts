export interface DeclarativeOidcConfig {
    issuerUrl: string;
    clientId: string;
    clientSecret?: string;
    redirectUri?: string;
    scopes?: string;
    providerName?: string;
    allowedEmails?: string[];
    allowedGroups?: string[];
    groupsClaim?: string;
    autoProvision?: boolean;
    allowAnyUser?: boolean;
    disablePasswordLogin?: boolean;
    autoRedirect?: boolean;
    requireVerifiedEmail?: boolean;
    postLogoutRedirectUri?: string;
}
export interface OidcConfig {
    issuerUrl: string;
    clientId: string;
    clientSecret: string | null;
    redirectUri: string | null;
    scopes: string;
    providerName: string;
    allowedEmails: string[];
    allowedGroups: string[];
    groupsClaim: string;
    autoProvision: boolean;
    allowAnyUser: boolean;
    disablePasswordLogin: boolean;
    autoRedirect: boolean;
    requireVerifiedEmail: boolean;
    postLogoutRedirectUri: string | null;
}
export interface PublicOidcStatus {
    enabled: true;
    providerName: string;
    passwordLoginDisabled: boolean;
    autoRedirect: boolean;
    canAutoProvision: boolean;
}
export type OidcErrorCode = 'not_configured' | 'invalid_state' | 'exchange_failed' | 'unverified_email' | 'not_allowed' | 'no_account' | 'identity_mismatch' | 'provider_error';
export declare class OidcFlowError extends Error {
    readonly code: OidcErrorCode;
    constructor(code: OidcErrorCode, message: string);
}
export declare const OIDC_TX_COOKIE_NAME = "freellmapi_oidc_tx";
export declare function setDeclarativeOidcConfig(config: DeclarativeOidcConfig | null): void;
export declare function getOidcConfig(): OidcConfig | null;
export declare function getPublicOidcStatus(): PublicOidcStatus | null;
export declare function isPasswordLoginDisabled(): boolean;
export declare function sanitizeRedirectUri(cfg: OidcConfig, derivedOrigin: string): string;
export declare function startOidcAuthorization(params: {
    derivedOrigin: string;
    purpose: 'login' | 'reauth';
    sessionTokenHash?: string;
    expectedUserId?: number;
    returnPath?: string;
}): Promise<{
    authorizeUrl: string;
    cookieValue: string;
}>;
export type OidcCallbackResult = {
    purpose: 'login';
    exchangeCode: string;
    returnPath: string;
} | {
    purpose: 'reauth';
    returnPath: string;
};
export declare function completeOidcCallback(params: {
    callbackUrl: URL;
    stateParam: string | undefined;
    cookieValue: string | undefined;
}): Promise<OidcCallbackResult>;
export declare function consumeOidcExchangeCode(code: string | undefined): {
    token: string;
    email: string;
} | null;
export declare function getOidcEndSessionUrl(): Promise<string | null>;
/** Test hook to clear in-memory caches and pending flows between test cases. */
export declare function resetOidcState(): void;
//# sourceMappingURL=oidc.d.ts.map