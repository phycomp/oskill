import type { ToolDefinition } from './types.js';
export declare function staleOpencodeOverrides(configHome: string, homeDir: string): string[];
export declare const tools: ToolDefinition[];
export declare function getTool(id: string): ToolDefinition | undefined;
