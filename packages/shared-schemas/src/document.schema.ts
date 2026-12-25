import { z } from "zod";

export const riskLevelSchema = z.enum(["low", "medium", "high", "critical"]);
export const documentStatusSchema = z.enum(["draft", "in_review", "approved", "flagged"]);

export const documentSchema = z.object({
  id: z.string(),
  title: z.string(),
  doc_type: z.string(),
  counterparty: z.string(),
  status: documentStatusSchema,
  risk_score: z.number(),
  risk_level: riskLevelSchema,
  storage_key: z.string().nullable().optional(),
  content: z.string().optional(),
  owner_email: z.string().optional(),
  created_at: z.string().optional(),
  updated_at: z.string().optional(),
});

export const clauseSchema = z.object({
  id: z.string(),
  document_id: z.string(),
  clause_type: z.string(),
  severity: riskLevelSchema,
  excerpt: z.string(),
  recommendation: z.string(),
  created_at: z.string().optional(),
});

export type RiskLevel = z.infer<typeof riskLevelSchema>;
export type DocumentStatus = z.infer<typeof documentStatusSchema>;
export type DocumentItem = z.infer<typeof documentSchema>;
export type ClauseItem = z.infer<typeof clauseSchema>;
