import { z } from "zod";

export const engineHealthSchema = z.object({
  key: z.string(),
  name: z.string(),
  status: z.enum(["healthy", "degraded", "offline"]),
  detail: z.string(),
});

export const systemHealthSchema = z.object({
  status: z.enum(["ok", "degraded"]),
  service: z.string(),
  version: z.string(),
  pyforge: z.object({
    connected: z.boolean(),
    url: z.string(),
    version: z.string().optional(),
    driver: z.string().optional(),
  }),
  metrics: z.object({
    documents: z.number(),
    clauses: z.number(),
    reviews: z.number(),
    comments: z.number(),
    files: z.number(),
    users: z.number(),
    functions: z.number(),
    schedules: z.number(),
    channels: z.number(),
    secrets: z.number(),
  }),
  engines: z.array(engineHealthSchema),
});

export type EngineHealth = z.infer<typeof engineHealthSchema>;
export type SystemHealth = z.infer<typeof systemHealthSchema>;
