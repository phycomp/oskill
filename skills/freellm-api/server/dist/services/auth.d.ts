export declare const OIDC_REAUTH_WINDOW_MS: number;
export type AuthSource = 'password' | 'oidc' | 'desktop';
export interface SessionUser {
    userId: number;
    email: string;
    authSource: AuthSource;
    hasLocalPassword: boolean;
    reauthenticatedAtMs: number | null;
}
export declare function hashSessionToken(s: string): string;
export declare function isSessionRecentlyReauthenticated(session: SessionUser, now?: number): boolean;
export declare function sessionReauthenticatedUntilMs(session: SessionUser, now?: number): number | null;
/** The one spelling of an address the DB is keyed on. Exported so callers that
 *  bucket by email (the login throttle in routes/auth.ts) key on exactly what
 *  verifyCredentials will look up — keying on anything else lets a padded
 *  address authenticate against the real row while landing in its own bucket. */
export declare function normalizeEmail(email: string): string;
export declare function userCount(): number;
/** Create a user. Throws { code: 'email_taken' } if the email already exists. */
export declare function createUser(email: string, password: string): SessionUser;
/** Create a passwordless user provisioned via OIDC (#2008). Stores a random
 *  unusable password hash so NOT NULL holds while has_local_password=0 blocks
 *  password sign-in and password-change endpoints. */
export declare function createPasswordlessUser(email: string): SessionUser;
/** Verify credentials. Returns the user on success, null on failure. */
export declare function verifyCredentials(email: string, password: string): SessionUser | null;
/** Desktop app only: a session for the install's account, creating the hidden
 *  machine account (`desktop@localhost`, random password nobody knows) on first
 *  run. The desktop window gets this over IPC; a browser tab on the same
 *  machine gets it from POST /api/auth/desktop-session (routes/auth.ts). */
export declare function desktopSessionToken(): string;
/** Mint a session and return the raw token (only the hash is persisted). */
export declare function createSession(userId: number, authSource?: AuthSource): string;
/** Mark an active session as freshly re-authenticated via OIDC step-up (#2008). */
export declare function stampSessionReauthenticated(tokenHash: string, now?: number): boolean;
/** Resolve a session token to its user, or null if missing/expired. */
export declare function validateSession(token: string | undefined | null): SessionUser | null;
export declare function deleteSession(token: string | undefined | null): void;
export declare const MAX_REAUTH_STRIKES = 3;
/** Count a wrong re-entered password. Returns true when this strike ended the
 * session (the token is deleted), false when the caller may retry. */
export declare function recordReauthFailure(userId: number, token: string | undefined | null): boolean;
export declare function clearReauthFailures(userId: number): void;
/** Test hook. */
export declare function resetReauthFailures(): void;
/** Update the email of the authenticated user after verifying the current password. Throws { code: 'email_taken' } on conflict. */
export declare function updateEmail(userId: number, currentPassword: string, newEmail: string): boolean;
/** Update the password of the authenticated user after verifying the current one. Invalidates all sessions on success. */
export declare function updatePassword(userId: number, currentPassword: string, newPassword: string): boolean;
/** The single account's email, or null before first-run setup. */
export declare function accountEmail(): string | null;
/**
 * Reset the password for the single existing user and invalidate all
 * sessions. Also restores has_local_password = 1 so the server-logged reset
 * code remains a reliable emergency recovery hatch for OIDC-only installs.
 * Returns the user, or null if no user exists.
 */
export declare function resetUserPassword(newPassword: string): SessionUser | null;
//# sourceMappingURL=auth.d.ts.map