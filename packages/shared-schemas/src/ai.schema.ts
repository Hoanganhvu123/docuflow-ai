import { z } from "zod";

export const aiModelSchema = z.object({
  id: z.string(),
  provider: z.string().optional(),
  modelId: z.string().optional(),
});

export const aiChatReplySchema = z.object({
  text: z.string(),
  model: z.string(),
  latencyMs: z.number(),
  usage: z
    .object({
      promptTokens: z.number().optional(),
      completionTokens: z.number().optional(),
      totalTokens: z.number().optional(),
    })
    .optional(),
});

export type AIModel = z.infer<typeof aiModelSchema>;
export type AIChatReply = z.infer<typeof aiChatReplySchema>;
