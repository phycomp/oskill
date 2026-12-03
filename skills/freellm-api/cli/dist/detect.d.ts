export interface DetectedClient {
    /** `cli` — the `codex` binary is on PATH; `desktop` — the ChatGPT desktop
     *  app is installed (macOS); `both` — self-explanatory. */
    kind: 'cli' | 'desktop' | 'both';
    /** Absolute path of the first `codex` binary found on PATH, when present. */
    cliPath?: string;
    /** Absolute path of the ChatGPT.app bundle, when present. */
    desktopPath?: string;
}
/** Where the ChatGPT desktop app lives per platform. Only macOS ships a
 *  well-known .app bundle; Windows/Linux register no stable path we can
 *  probe cheaply, so those return nothing (a UI integration there would need
 *  registry/freedesktop lookups — out of scope). */
export declare function desktopAppPath(platform?: string): string | undefined;
/** Detects the `codex` CLI on PATH and the ChatGPT desktop app on macOS.
 *  Only the `codex` binary is probed: the CLI still ships and runs as
 *  `codex`, and that is the only surface `setup-codex` configures. */
export declare function detectChatGptClient(platform?: string): DetectedClient | undefined;
/** Human-readable guidance appended to `setup-codex` output. This setup only
 *  writes the Codex CLI config, so the desktop app is reported but never
 *  configured. */
export declare function clientNotes(client: DetectedClient | undefined): string[];
