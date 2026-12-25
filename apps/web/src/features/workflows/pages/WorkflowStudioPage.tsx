import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Background, Controls, ReactFlow, type Edge, type Node } from "@xyflow/react";
import { Loader2, Play } from "lucide-react";
import { Badge, Button, Card } from "@docuflow-ai/ui";
import type {
  ComponentSpec,
  DocumentItem,
  WorkflowRunResult,
} from "@docuflow-ai/shared-schemas";
import { apiRequest } from "../../../lib/api/client";
import { useAppStore } from "../../../stores/useAppStore";
import { useWorkflowStore } from "../../../stores/useWorkflowStore";
import { PipelineNode } from "../components/PipelineNode";

const NODE_TYPES = { pipelineNode: PipelineNode };

export function WorkflowStudioPage() {
  const qc = useQueryClient();
  const flash = useAppStore((s) => s.flash);
  const setError = useAppStore((s) => s.setError);
  const { isRunning, setRunning, lastRun, setLastRun, selectedNodeId, setSelectedNodeId, checkpoints } =
    useWorkflowStore();
  const [selectedDocId, setSelectedDocId] = useState("");

  const { data: tplData } = useQuery({
    queryKey: ["workflow-templates"],
    queryFn: () =>
      apiRequest<{ templates: { name: string; nodes: Node[]; edges: Edge[] }[] }>(
        "/workflows/templates"
      ),
  });
  const { data: compData } = useQuery({
    queryKey: ["workflow-components"],
    queryFn: () => apiRequest<{ components: ComponentSpec[] }>("/workflows/components"),
  });
  const { data: docs = [] } = useQuery({
    queryKey: ["documents"],
    queryFn: () => apiRequest<DocumentItem[]>("/documents"),
  });
  const { data: runsData } = useQuery({
    queryKey: ["workflow-runs"],
    queryFn: () =>
      apiRequest<{
        runs: {
          id: string;
          workflow_name: string;
          status: string;
          total_duration_ms: number;
          risk_score: number;
          node_count: number;
        }[];
      }>("/workflows/runs"),
  });

  const activeTemplate = tplData?.templates[0];
  const activeDocId = selectedDocId || docs[0]?.id || "";
  const activeCheckpoint = selectedNodeId ? checkpoints[selectedNodeId] : null;

  const handleRunDag = async () => {
    setRunning(true);
    try {
      const result = await apiRequest<WorkflowRunResult>("/workflows/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          document_id: activeDocId || null,
          model: "google/gemini-2.5-flash",
          role: "counsel",
        }),
      });
      setLastRun(result);
      void qc.invalidateQueries({ queryKey: ["workflow-runs"] });
      void qc.invalidateQueries({ queryKey: ["health"] });
      void qc.invalidateQueries({ queryKey: ["documents"] });
      flash(`DAG completed (${result.checkpoints.length} nodes · ${result.totalDurationMs}ms)`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Workflow execution failed");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-5">
      <Card className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="text-sm font-semibold">Contract Review DAG Studio</h2>
            <Badge tone="neutral">Langflow lfx Pattern</Badge>
            {lastRun && <Badge tone="success">{lastRun.totalDurationMs}ms</Badge>}
          </div>
          <p className="text-xs text-[#6B7280] mt-0.5">
            Executes Kahn topological sort across Document Loader → Python Edge Scanner → AI Legal Copilot &amp; Compliance Persist → Executive Redline.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <select
            value={activeDocId}
            onChange={(e) => setSelectedDocId(e.target.value)}
            className="rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] px-2.5 py-2 text-xs max-w-[240px]"
          >
            {docs.map((d) => (
              <option key={d.id} value={d.id}>
                {d.title}
              </option>
            ))}
          </select>
          <Button variant="accent" onClick={() => void handleRunDag()} disabled={isRunning}>
            {isRunning ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
            Run DAG Flow
          </Button>
        </div>
      </Card>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
        <div className="xl:col-span-2 h-[420px] rounded-xl border border-[#E5E7EB] bg-white overflow-hidden">
          {activeTemplate && (
            <ReactFlow
              nodes={activeTemplate.nodes}
              edges={activeTemplate.edges}
              nodeTypes={NODE_TYPES}
              fitView
              onNodeClick={(_e, node) => setSelectedNodeId(node.id)}
              proOptions={{ hideAttribution: true }}
            >
              <Background color="#E5E7EB" gap={18} />
              <Controls />
            </ReactFlow>
          )}
        </div>

        <Card className="flex flex-col h-[420px]">
          <h3 className="text-sm font-semibold mb-2">Node Checkpoint Inspector</h3>
          {activeCheckpoint ? (
            <div className="flex-1 min-h-0 flex flex-col gap-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-[#111827]">{activeCheckpoint.label}</span>
                <Badge tone="success">{activeCheckpoint.durationMs}ms</Badge>
              </div>
              <pre className="flex-1 overflow-auto rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] p-3 text-[11px] font-mono text-[#1F2937] whitespace-pre-wrap break-words">
                {JSON.stringify(activeCheckpoint.output, null, 2)}
              </pre>
            </div>
          ) : (
            <p className="text-xs text-[#6B7280]">
              Click <strong>Run DAG Flow</strong> to execute all 5 nodes live against PyForge v2.2.0, then click any node to inspect its checkpoint payload.
            </p>
          )}
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <h3 className="text-sm font-semibold mb-3">
            Component Registry ({compData?.components.length ?? 0})
          </h3>
          <div className="divide-y divide-[#F3F4F6]">
            {(compData?.components ?? []).map((c) => (
              <div key={c.componentType} className="py-2.5 flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="text-xs font-semibold text-[#111827]">{c.displayName}</div>
                  <div className="text-[11px] text-[#6B7280]">{c.description}</div>
                </div>
                <Badge tone="neutral" className="shrink-0">
                  {c.category}
                </Badge>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <h3 className="text-sm font-semibold mb-3">Persisted Workflow Runs (PyForge DB)</h3>
          <div className="divide-y divide-[#F3F4F6]">
            {(runsData?.runs ?? []).length === 0 ? (
              <p className="text-xs text-[#6B7280] py-4">No persisted runs yet. Click Run DAG Flow.</p>
            ) : (
              (runsData?.runs ?? []).slice(0, 6).map((r) => (
                <div key={r.id} className="py-2.5 flex items-center justify-between text-xs gap-2">
                  <div className="min-w-0">
                    <span className="font-medium truncate">{r.workflow_name}</span>
                    <span className="ml-2 text-[#6B7280]">{r.node_count} nodes</span>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <span className="font-mono text-[#6B7280]">{r.total_duration_ms}ms</span>
                    <Badge tone={r.risk_score >= 35 ? "danger" : "success"}>
                      Risk {r.risk_score}
                    </Badge>
                  </div>
                </div>
              ))
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}
