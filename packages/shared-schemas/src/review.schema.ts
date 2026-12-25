import { z } from "zod";
import { clauseSchema, riskLevelSchema } from "./document.schema";

export const reviewCommentSchema = z.object({
  id: z.string(),
  document_id: z.string(),
  author: z.string(),
  body: z.string(),
  created_at: z.string().optional(),
});

export const analyzeResultSchema = z.object({
  riskScore: z.number(),
  riskLevel: riskLevelSchema,
  clauseCount: z.number(),
  clauses: z.array(
    clauseSchema.omit({ id: true, document_id: true, created_at: true }).extend({
      clauseType: z.string(),
    })
  ),
  summary: z.string(),
  runtime: z.string().optional(),
  durationMs: z.number().optional(),
  functionSlug: z.string().optional(),
});

export type ReviewComment = z.infer<typeof reviewCommentSchema>;
export type AnalyzeResult = z.infer<typeof analyzeResultSchema>;
