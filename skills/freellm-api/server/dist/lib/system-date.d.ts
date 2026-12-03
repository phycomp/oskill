import type { ChatMessage } from '@freellmapi/shared/types.js';
export interface ToolLike {
    type?: string;
    function?: {
        name?: string;
    };
}
export declare const SYSTEM_DATE_SETTING = "inject_system_date";
export declare const SYSTEM_DATE_MODES: readonly ["off", "web_search", "always"];
export type SystemDateMode = (typeof SYSTEM_DATE_MODES)[number];
/**
 * Resolve the effective system-date injection mode.
 * Precedence: dashboard setting (`settings.inject_system_date`) >
 * env var (`FREELLMAPI_INJECT_SYSTEM_DATE`) > default `'off'`.
 */
export declare function getSystemDateMode(): SystemDateMode;
export declare function setSystemDateMode(mode: SystemDateMode): SystemDateMode;
export declare function formatSystemDatePrompt(now?: Date): string;
/**
 * True when the request includes a web-search tool (e.g. Claude Code / Codex
 * `web_search`, or an OpenAI function tool named `web_search` / `search_web`)
 * or Playground's injected web-search context (`Web search results for "..."`).
 */
export declare function hasWebSearchInRequest(messages: readonly ChatMessage[], tools?: readonly ToolLike[]): boolean;
/**
 * Skip injection if a leading system/developer prompt already provides the
 * current date (for example, coding agents like Claude Code or replayed turns).
 */
export declare function alreadyHasDateContext(messages: readonly ChatMessage[]): boolean;
/**
 * Prepend a date-only system message (`Current date: YYYY-MM-DD (UTC).`) when
 * enabled by mode and not already present in the caller's system prompt.
 * Never mutates the caller's array; returns the original reference when no-op.
 */
export declare function maybeInjectSystemDate(messages: ChatMessage[], opts?: {
    mode?: SystemDateMode;
    tools?: readonly ToolLike[];
    now?: Date;
}): ChatMessage[];
//# sourceMappingURL=system-date.d.ts.map