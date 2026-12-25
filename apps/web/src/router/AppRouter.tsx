import { Navigate, Route, Routes } from "react-router-dom";
import { AnalyzerPage } from "../features/analyzer/pages/AnalyzerPage";
import { AccountPage } from "../features/auth/pages/AccountPage";
import { CompliancePage } from "../features/compliance/pages/CompliancePage";
import { CopilotPage } from "../features/copilot/pages/CopilotPage";
import { DocumentDetailPage } from "../features/documents/pages/DocumentDetailPage";
import { DocumentsPage } from "../features/documents/pages/DocumentsPage";
import { OverviewPage } from "../features/overview/pages/OverviewPage";
import { WorkflowStudioPage } from "../features/workflows/pages/WorkflowStudioPage";
import { AppLayout } from "../layout/AppLayout";

export function AppRouter() {
  return (
    <AppLayout>
      <Routes>
        <Route path="/" element={<OverviewPage />} />
        <Route path="/workflows" element={<WorkflowStudioPage />} />
        <Route path="/documents" element={<DocumentsPage />} />
        <Route path="/documents/:id" element={<DocumentDetailPage />} />
        <Route path="/analyzer" element={<AnalyzerPage />} />
        <Route path="/copilot" element={<CopilotPage />} />
        <Route path="/compliance" element={<CompliancePage />} />
        <Route path="/account" element={<AccountPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AppLayout>
  );
}
