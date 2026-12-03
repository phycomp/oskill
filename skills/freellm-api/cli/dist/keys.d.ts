export interface KeyCommandOptions {
    url: string;
    args: string[];
    token?: string;
    key?: string;
    keyId?: number;
    timeoutMs?: number;
    dryRun: boolean;
}
export declare function keysHelp(): string;
export declare function runKeys(options: KeyCommandOptions, prompt: () => Promise<string>): Promise<number>;
