import { existsSync } from 'node:fs';
import path from 'node:path';
const PROVIDER_ID = 'freellmapi';
export function opencodeDbPath(homeDir) {
    const dataHome = process.env.XDG_DATA_HOME?.trim() || path.join(homeDir, '.local', 'share');
    return path.join(dataHome, 'opencode', 'opencode.db');
}
/** Point OpenCode's stored freellmapi credential at `key`. `open` is null
 *  when the host has no SQLite driver. */
export function syncOpencodeCredential(dbPath, key, open) {
    if (!existsSync(dbPath))
        return { status: 'no-database', dbPath };
    if (!open)
        return { status: 'unavailable', dbPath };
    let db;
    try {
        db = open(dbPath);
        // OpenCode may be running and holding the WAL; wait briefly instead of failing.
        db.exec('PRAGMA busy_timeout = 3000');
        const table = db.prepare("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'credential'").all();
        if (table.length === 0)
            return { status: 'no-table', dbPath };
        const rows = db.prepare('SELECT id, value FROM credential WHERE integration_id = ?').all(PROVIDER_ID);
        if (rows.length === 0)
            return { status: 'no-row', dbPath };
        const update = db.prepare('UPDATE credential SET value = ?, time_updated = ? WHERE id = ?');
        let changed = 0;
        for (const row of rows) {
            let value;
            try {
                const parsed = JSON.parse(row.value);
                value = parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : {};
            }
            catch {
                value = {};
            }
            if (value.key === key)
                continue;
            // Keep whatever shape OpenCode stored; only the key changes.
            const next = { type: 'key', ...value, key };
            update.run(JSON.stringify(next), Date.now(), row.id);
            changed += 1;
        }
        return changed ? { status: 'updated', rows: changed, dbPath } : { status: 'unchanged', dbPath };
    }
    catch (err) {
        return { status: 'failed', dbPath, error: err.message };
    }
    finally {
        try {
            db?.close();
        }
        catch { /* ignore */ }
    }
}
/** A node:sqlite opener when this Node has it (22.13+, or Electron on Node 22),
 *  else null. */
export async function nodeSqliteOpener() {
    try {
        const sqlite = await import('node:sqlite');
        return (file) => new sqlite.DatabaseSync(file);
    }
    catch {
        return null;
    }
}
/** The line to show the user for a sync result, or null when there is
 *  nothing worth saying. */
export function credentialSyncNote(result) {
    switch (result.status) {
        case 'updated':
            return `Updated the FreeLLMAPI key stored in OpenCode's database (${result.dbPath}).`;
        case 'unavailable':
            return 'OpenCode 2.4+ keeps a stored copy of the key that this Node.js cannot update. If OpenCode says '
                + '"Invalid API key", run this command again with Node.js 22.13 or newer.';
        case 'failed':
            return 'Could not update the key stored in OpenCode\'s database. If OpenCode says "Invalid API key", '
                + 'close OpenCode and run the setup again.';
        default:
            return null;
    }
}
