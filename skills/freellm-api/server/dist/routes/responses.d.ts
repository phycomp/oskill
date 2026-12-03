import type { Request, Response } from 'express';
import { z } from 'zod';
import type { ChatMessage, ChatToolCall, ChatToolDefinition, ChatToolChoice } from '@freellmapi/shared/types.js';
export declare const responsesRouter: import("express-serve-static-core").Router;
declare const responsesRequestSchema: z.ZodObject<{
    text: z.ZodOptional<z.ZodNullable<z.ZodObject<{
        format: z.ZodOptional<z.ZodObject<{
            type: z.ZodEnum<{
                text: "text";
                json_object: "json_object";
                json_schema: "json_schema";
            }>;
            name: z.ZodOptional<z.ZodString>;
            strict: z.ZodOptional<z.ZodNullable<z.ZodBoolean>>;
            schema: z.ZodOptional<z.ZodRecord<z.ZodString, z.ZodUnknown>>;
        }, z.core.$loose>>;
    }, z.core.$loose>>>;
    top_k: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    min_p: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    seed: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    presence_penalty: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    frequency_penalty: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    repetition_penalty: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    logit_bias: z.ZodOptional<z.ZodNullable<z.ZodRecord<z.ZodString, z.ZodNumber>>>;
    logprobs: z.ZodOptional<z.ZodNullable<z.ZodBoolean>>;
    top_logprobs: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    response_format: z.ZodOptional<z.ZodNullable<z.ZodObject<{
        type: z.ZodEnum<{
            text: "text";
            json_object: "json_object";
            json_schema: "json_schema";
        }>;
        json_schema: z.ZodOptional<z.ZodObject<{
            name: z.ZodOptional<z.ZodString>;
            strict: z.ZodOptional<z.ZodNullable<z.ZodBoolean>>;
            schema: z.ZodOptional<z.ZodRecord<z.ZodString, z.ZodUnknown>>;
        }, z.core.$loose>>;
    }, z.core.$loose>>>;
    reasoning_effort: z.ZodOptional<z.ZodUnknown>;
    reasoning: z.ZodOptional<z.ZodNullable<z.ZodObject<{
        effort: z.ZodOptional<z.ZodUnknown>;
        max_tokens: z.ZodOptional<z.ZodUnknown>;
    }, z.core.$loose>>>;
    max_completion_tokens: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    model: z.ZodOptional<z.ZodString>;
    instructions: z.ZodOptional<z.ZodNullable<z.ZodString>>;
    input: z.ZodUnion<readonly [z.ZodString, z.ZodArray<z.ZodUnion<readonly [z.ZodObject<{
        type: z.ZodLiteral<"function_call">;
        call_id: z.ZodString;
        name: z.ZodString;
        arguments: z.ZodString;
        id: z.ZodOptional<z.ZodString>;
    }, z.core.$strip>, z.ZodObject<{
        type: z.ZodLiteral<"function_call_output">;
        call_id: z.ZodString;
        output: z.ZodUnion<readonly [z.ZodString, z.ZodArray<z.ZodObject<{
            type: z.ZodString;
        }, z.core.$loose>>, z.ZodRecord<z.ZodString, z.ZodUnknown>]>;
    }, z.core.$strip>, z.ZodObject<{
        type: z.ZodLiteral<"computer_call">;
        call_id: z.ZodString;
        action: z.ZodOptional<z.ZodRecord<z.ZodString, z.ZodUnknown>>;
        id: z.ZodOptional<z.ZodString>;
    }, z.core.$loose>, z.ZodObject<{
        type: z.ZodLiteral<"computer_call_output">;
        call_id: z.ZodString;
        output: z.ZodOptional<z.ZodUnion<readonly [z.ZodString, z.ZodArray<z.ZodObject<{
            type: z.ZodString;
        }, z.core.$loose>>, z.ZodRecord<z.ZodString, z.ZodUnknown>]>>;
        id: z.ZodOptional<z.ZodString>;
    }, z.core.$loose>, z.ZodObject<{
        type: z.ZodLiteral<"reasoning">;
        summary: z.ZodOptional<z.ZodUnion<readonly [z.ZodString, z.ZodArray<z.ZodObject<{
            type: z.ZodString;
        }, z.core.$loose>>]>>;
        content: z.ZodOptional<z.ZodUnion<readonly [z.ZodString, z.ZodArray<z.ZodObject<{
            type: z.ZodString;
        }, z.core.$loose>>]>>;
        id: z.ZodOptional<z.ZodString>;
    }, z.core.$loose>, z.ZodObject<{
        type: z.ZodLiteral<"local_shell_call">;
        call_id: z.ZodOptional<z.ZodString>;
        action: z.ZodOptional<z.ZodRecord<z.ZodString, z.ZodUnknown>>;
        id: z.ZodOptional<z.ZodString>;
    }, z.core.$loose>, z.ZodObject<{
        type: z.ZodLiteral<"additional_tools">;
        id: z.ZodOptional<z.ZodString>;
        role: z.ZodOptional<z.ZodString>;
        tools: z.ZodOptional<z.ZodArray<z.ZodRecord<z.ZodString, z.ZodUnknown>>>;
    }, z.core.$loose>, z.ZodObject<{
        type: z.ZodEnum<{
            web_search_call: "web_search_call";
            file_search_call: "file_search_call";
            code_interpreter_call: "code_interpreter_call";
            image_generation_call: "image_generation_call";
            mcp_call: "mcp_call";
            mcp_list_tools: "mcp_list_tools";
            mcp_approval_request: "mcp_approval_request";
            mcp_approval_response: "mcp_approval_response";
            item_reference: "item_reference";
        }>;
        id: z.ZodOptional<z.ZodString>;
    }, z.core.$loose>, z.ZodObject<{
        type: z.ZodOptional<z.ZodLiteral<"message">>;
        role: z.ZodEnum<{
            system: "system";
            user: "user";
            assistant: "assistant";
            developer: "developer";
        }>;
        content: z.ZodUnion<readonly [z.ZodString, z.ZodArray<z.ZodObject<{
            type: z.ZodString;
        }, z.core.$loose>>]>;
    }, z.core.$strip>]>>]>;
    stream: z.ZodOptional<z.ZodBoolean>;
    temperature: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    top_p: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    max_output_tokens: z.ZodOptional<z.ZodNullable<z.ZodNumber>>;
    tools: z.ZodOptional<z.ZodArray<z.ZodObject<{
        type: z.ZodString;
        name: z.ZodOptional<z.ZodString>;
        description: z.ZodOptional<z.ZodNullable<z.ZodString>>;
        parameters: z.ZodOptional<z.ZodNullable<z.ZodRecord<z.ZodString, z.ZodUnknown>>>;
        strict: z.ZodOptional<z.ZodNullable<z.ZodBoolean>>;
    }, z.core.$loose>>>;
    fusion: z.ZodOptional<z.ZodObject<{
        models: z.ZodOptional<z.ZodArray<z.ZodString>>;
        k: z.ZodOptional<z.ZodNumber>;
        judge: z.ZodOptional<z.ZodString>;
        strategy: z.ZodOptional<z.ZodEnum<{
            synthesize: "synthesize";
            best_of: "best_of";
        }>>;
        expose_panel: z.ZodOptional<z.ZodBoolean>;
    }, z.core.$strip>>;
    tool_choice: z.ZodOptional<z.ZodUnion<readonly [z.ZodEnum<{
        none: "none";
        auto: "auto";
        required: "required";
    }>, z.ZodObject<{
        type: z.ZodLiteral<"function">;
        name: z.ZodString;
    }, z.core.$loose>]>>;
    parallel_tool_calls: z.ZodOptional<z.ZodNullable<z.ZodBoolean>>;
}, z.core.$loose>;
type ResponsesRequest = z.infer<typeof responsesRequestSchema>;
export declare function responsesInputHasFileIdImage(req: ResponsesRequest): boolean;
export declare function responsesInputRequestsComputerUse(req: ResponsesRequest): boolean;
export declare function toChatMessages(req: ResponsesRequest): ChatMessage[];
export declare function toChatTools(tools?: ResponsesRequest['tools']): ChatToolDefinition[] | undefined;
export declare function toChatToolChoice(tc?: ResponsesRequest['tool_choice']): ChatToolChoice | undefined;
/**
 * Responses-API `incomplete_details.reason` for an upstream chat finish
 * reason, or undefined when the response ran to completion.
 */
export declare function incompleteReason(finishReason: string | null | undefined): 'max_output_tokens' | 'content_filter' | undefined;
export declare function buildResponseObject(opts: {
    id: string;
    model: string;
    text: string;
    toolCalls: ChatToolCall[];
    promptTokens: number;
    completionTokens: number;
    reasoningTokens?: number;
    cachedTokens?: number;
    metadata?: Record<string, string>;
    incompleteReason?: 'max_output_tokens' | 'content_filter';
}): {
    metadata?: Record<string, string> | undefined;
    model: string;
    output: any[];
    output_text: string;
    usage: {
        input_tokens: number;
        input_tokens_details: {
            cached_tokens: number;
        };
        output_tokens: number;
        output_tokens_details: {
            reasoning_tokens: number;
        };
        total_tokens: number;
    };
    incomplete_details?: {
        reason: "content_filter" | "max_output_tokens";
    } | undefined;
    id: string;
    object: string;
    created_at: number;
    status: string;
};
export declare function handleResponses(req: Request, res: Response): Promise<void>;
export {};
//# sourceMappingURL=responses.d.ts.map