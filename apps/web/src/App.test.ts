import { describe, expect, it } from "vitest";
import { workflowRunResultSchema } from "@docuflow-ai/shared-schemas";
import { getTranslations } from "./lib/i18n/translations";
import { formatBytes } from "./lib/utils/format";

describe("DocuFlow AI frontend helpers & schemas", () => {
  it("formats byte sizes cleanly", () => {
    expect(formatBytes(0)).toBe("0 B");
    expect(formatBytes(1024)).toBe("1.0 KB");
  });

  it("supports live EN and VI translations", () => {
    expect(getTranslations("en").nav.workflows).toBe("DAG Studio");
    expect(getTranslations("vi").nav.documents).toBe("Hợp đồng");
  });

  it("validates workflow run payloads with shared Zod schema", () => {
    const parsed = workflowRunResultSchema.parse({
      runId: "run-1",
      workflowName: "Contract Review DAG",
      status: "completed",
      order: ["node_loader", "node_scanner"],
      totalDurationMs: 42.5,
      checkpoints: [],
      finalOutput: { riskScore: 26 },
    });
    expect(parsed.status).toBe("completed");
  });
});
