import { create } from "zustand";
import type { VertexCheckpoint, WorkflowRunResult } from "@docuflow-ai/shared-schemas";

interface WorkflowState {
  isRunning: boolean;
  selectedNodeId: string | null;
  lastRun: WorkflowRunResult | null;
  checkpoints: Record<string, VertexCheckpoint>;
  setRunning: (v: boolean) => void;
  setSelectedNodeId: (id: string | null) => void;
  setLastRun: (run: WorkflowRunResult) => void;
}

export const useWorkflowStore = create<WorkflowState>((set) => ({
  isRunning: false,
  selectedNodeId: "node_redline",
  lastRun: null,
  checkpoints: {},
  setRunning: (v) => set({ isRunning: v }),
  setSelectedNodeId: (id) => set({ selectedNodeId: id }),
  setLastRun: (run) => {
    const map: Record<string, VertexCheckpoint> = {};
    for (const cp of run.checkpoints) map[cp.vertexId] = cp;
    set({ lastRun: run, checkpoints: map, selectedNodeId: "node_redline" });
  },
}));
