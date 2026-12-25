import { Handle, Position, type NodeProps } from "@xyflow/react";
import { Bot, CheckSquare, Database, FileText, ShieldAlert } from "lucide-react";
import { useWorkflowStore } from "../../../stores/useWorkflowStore";

const ICONS: Record<string, typeof FileText> = {
  FileText,
  ShieldAlert,
  Bot,
  Database,
  CheckSquare,
};

interface PipelineNodeData extends Record<string, unknown> {
  label: string;
  componentType: string;
  category: string;
  description: string;
  icon: string;
}

export function PipelineNode({ id, data, selected }: NodeProps) {
  const nd = data as PipelineNodeData;
  const checkpoint = useWorkflowStore((s) => s.checkpoints[id]);
  const isRunning = useWorkflowStore((s) => s.isRunning);
  const Icon = ICONS[nd.icon] || FileText;

  return (
    <div
      className={`w-52 rounded-xl border bg-white px-3.5 py-3 shadow-xs transition ${
        selected
          ? "border-[#DC2626] ring-2 ring-red-100"
          : checkpoint?.status === "completed"
            ? "border-emerald-300"
            : "border-[#E5E7EB]"
      }`}
    >
      <Handle type="target" position={Position.Left} className="!bg-[#111827] !w-2.5 !h-2.5" />
      <div className="flex items-start gap-2.5">
        <div className="rounded-lg bg-[#F3F4F6] p-1.5 shrink-0">
          <Icon className="h-4 w-4 text-[#111827]" />
        </div>
        <div className="min-w-0 flex-1">
          <div className="truncate text-xs font-semibold text-[#111827]">{nd.label}</div>
          <div className="text-[10px] font-medium uppercase tracking-wide text-[#6B7280]">
            {nd.category}
          </div>
        </div>
      </div>
      <div className="mt-2.5 flex items-center justify-between border-t border-[#F3F4F6] pt-2 text-[10px]">
        <span className="inline-flex items-center gap-1 font-medium text-[#4B5563]">
          <span
            className={`h-1.5 w-1.5 rounded-full ${
              checkpoint?.status === "completed"
                ? "bg-emerald-500"
                : isRunning
                  ? "bg-amber-500 animate-pulse"
                  : "bg-zinc-300"
            }`}
          />
          {checkpoint ? checkpoint.status : isRunning ? "running" : "idle"}
        </span>
        <span className="font-mono text-[#6B7280]">
          {checkpoint ? `${checkpoint.durationMs}ms` : "—"}
        </span>
      </div>
      <Handle type="source" position={Position.Right} className="!bg-[#111827] !w-2.5 !h-2.5" />
    </div>
  );
}
