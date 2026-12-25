export const TRANSLATIONS = {
  en: {
    brandSub: "PyForge v2.2 × Langflow DAG",
    nav: {
      overview: "Overview",
      workflows: "DAG Studio",
      documents: "Documents",
      analyzer: "Risk Scanner",
      copilot: "AI Copilot",
      compliance: "Compliance Ops",
      account: "Account",
    },
    demoLogin: "Demo Counsel Sign-In",
    signOut: "Sign out",
    heroTitle: "Contract Intelligence & Workflow Platform",
    heroSub: "InsForge-grade modular monorepo powered by all 8 PyForge v2.2.0 engines and a Langflow-inspired DAG execution engine.",
    openWorkflow: "Open DAG Studio",
    openDocuments: "Browse Contracts",
    enginesTitle: "Live PyForge 8-Engine Status",
  },
  vi: {
    brandSub: "PyForge v2.2 × Langflow DAG",
    nav: {
      overview: "Tổng quan",
      workflows: "DAG Studio",
      documents: "Hợp đồng",
      analyzer: "Quét rủi ro",
      copilot: "AI Copilot",
      compliance: "Tuân thủ Ops",
      account: "Tài khoản",
    },
    demoLogin: "Đăng nhập Demo",
    signOut: "Đăng xuất",
    heroTitle: "Nền tảng Hợp đồng & Quy trình AI",
    heroSub: "Monorepo chuẩn InsForge chạy đủ 8 engine PyForge v2.2.0 kết hợp kiến trúc DAG lấy cảm hứng từ Langflow.",
    openWorkflow: "Mở DAG Studio",
    openDocuments: "Xem hợp đồng",
    enginesTitle: "Trạng thái sống 8 Engine PyForge",
  },
} as const;

export function getTranslations(locale: "en" | "vi") {
  return TRANSLATIONS[locale];
}
