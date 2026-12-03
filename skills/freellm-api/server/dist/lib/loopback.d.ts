export declare const isLoopbackAddress: (value: string | undefined) => boolean;
export declare const forwardedPeerAddress: (header: string | string[] | undefined) => string;
export declare const isLoopbackRequest: (req: {
    socket?: {
        remoteAddress?: string;
    };
    headers: Record<string, string | string[] | undefined>;
}) => boolean;
//# sourceMappingURL=loopback.d.ts.map