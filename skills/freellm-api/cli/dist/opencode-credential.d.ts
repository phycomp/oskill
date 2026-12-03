/** The subset of a synchronous SQLite handle we use. Both node:sqlite's
 *  DatabaseSync and better-sqlite3's Database fit it. */
export interface SqliteLike {
    prepare(sql: string): {
        all(...params: unknown[]): unknown[];
        run(...params: unknown[]): unknown;
    };
    exec(sql: string): unknown;
    close(): unknown;
}
export type OpenSqlite = (file: string) => SqliteLike;
export type CredentialSync = {
    status: 'updated';
    rows: number;
    dbPath: string;
} | {
    status: 'unchanged' | 'no-database' | 'no-table' | 'no-row';
    dbPath: string;
} | {
    status: 'unavailable' | 'failed';
    dbPath: string;
    error?: string;
};
export declare function opencodeDbPath(homeDir: string): string;
/** Point OpenCode's stored freellmapi credential at `key`. `open` is null
 *  when the host has no SQLite driver. */
export declare function syncOpencodeCredential(dbPath: string, key: string, open: OpenSqlite | null): CredentialSync;
/** A node:sqlite opener when this Node has it (22.13+, or Electron on Node 22),
 *  else null. */
export declare function nodeSqliteOpener(): Promise<OpenSqlite | null>;
/** The line to show the user for a sync result, or null when there is
 *  nothing worth saying. */
export declare function credentialSyncNote(result: CredentialSync): string | null;
