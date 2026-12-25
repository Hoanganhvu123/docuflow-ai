import { z } from "zod";

export const componentFieldSchema = z.object({
  name: z.string(),
  displayName: z.string(),
  type: z.string(),
  description: z.string().optional(),
});

export const componentSpecSchema = z.object({
  componentType: z.string(),
  displayName: z.string(),
  description: z.string(),
  category: z.string(),
  icon: z.string(),
  inputs: z.array(componentFieldSchema),
  outputs: z.array(componentFieldSchema),
});

export const workflowNodeSchema = z.object({
  id: z.string(),
  type: z.string(),
  position: z.object({ x: z.number(), y: z.number() }),
  data: z.object({
    label: z.string(),
    componentType: z.string(),
    category: z.string(),
    description: z.string(),
    icon: z.string(),
  }),
});

export const workflowEdgeSchema = z.object({
  id: z.string(),
  source: z.string(),
  target: z.string(),
  animated: z.boolean().optional(),
});

export const vertexCheckpointSchema = z.object({
  vertexId: z.string(),
  componentType: z.string(),
  label: z.string(),
  status: z.string(),
  durationMs: z.number(),
  output: z.record(z.string(), z.unknown()),
});

export const workflowRunResultSchema = z.object({
  runId: z.string(),
  workflowName: z.string(),
  status: z.string(),
  order: z.array(z.string()),
  totalDurationMs: z.number(),
  checkpoints: z.array(vertexCheckpointSchema),
  finalOutput: z.record(z.string(), z.unknown()),
});

export type ComponentSpec = z.infer<typeof componentSpecSchema>;
export type WorkflowNode = z.infer<typeof workflowNodeSchema>;
export type WorkflowEdge = z.infer<typeof workflowEdgeSchema>;
export type VertexCheckpoint = z.infer<typeof vertexCheckpointSchema>;
export type WorkflowRunResult = z.infer<typeof workflowRunResultSchema>;
