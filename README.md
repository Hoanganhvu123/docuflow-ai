# DocuFlow AI v1.0.0

**Enterprise Contract Intelligence & Visual Workflow Platform** — scaffolded via **`pyforge new docuflow-ai --template enterprise-monorepo`**, combining:

1. **InsForge v2.3.5 Enterprise Monorepo** (`turbo.json`, `packages/shared-schemas`, `packages/ui`, feature-sliced React 19, layered Python FastAPI, `openapi/`, `.agents/skills/`, `migrations/`).
2. **Langflow (`lfx`) Architecture** (thread-safe `ServiceManager` DI, `(subject, domain, object, action)` RBAC `AuthorizationGuard`, `EventManager`, 5 typed PyForge `Component`s, Kahn topological `WorkflowGraph` with cycle detection & checkpoints, and an interactive **`@xyflow/react` Visual DAG Studio**).
3. **ALL 8 PyForge v2.2.0 Engines Live** (Auth RS256 JWT, Database, Object Storage, Python Edge Functions, AI Model Gateway, Realtime WS, Cron Schedules, Fernet Secrets & Audit Logs).

---

## Screenshots / Giao diện thực tế

All 8 screenshots verified via headless Chromium Playwright E2E against live `DocuFlow AI` (`:8200`) ↔ `PyForge v2.2.0` (`:7130`): **`pageErrors: 0`, `consoleErrors: 0`, `serverErrors: 0`, `api404s: 0`, `mobileOverflowPx: 0`**.

| Overview — 8/8 Live PyForge Engines | Langflow-Style Visual DAG Studio (`@xyflow/react`) |
| --- | --- |
| ![Overview](docs/screenshots/01-overview.png) | ![DAG Studio](docs/screenshots/02-workflow-dag-studio.png) |

| Contract Repository & Storage Vault | Document Detail & Extracted Risk Clauses |
| --- | --- |
| ![Documents](docs/screenshots/03-documents.png) | ![Document Detail](docs/screenshots/04-document-detail.png) |

| Python Edge Function Risk Scanner | Grounded AI Legal Copilot |
| --- | --- |
| ![Risk Scanner](docs/screenshots/05-analyzer.png) | ![AI Copilot](docs/screenshots/06-copilot.png) |

| Compliance Ops (Schedules · Realtime · Secrets · RBAC) | Mobile Responsive (`390×844` Zero Overflow) |
| --- | --- |
| ![Compliance Ops](docs/screenshots/07-compliance.png) | ![Mobile](docs/screenshots/08-mobile.png) |

---

## All 8 PyForge v2.2.0 Engines Wired Live

| # | Engine | Live Resource |
| - | --- | --- |
| 1 | **Auth (RS256 JWT)** | Sign Up / Sign In / 1-click Demo Counsel (`counsel@docuflow.ai`) |
| 2 | **Database** | `df_documents`, `df_clauses`, `df_reviews`, `df_comments`, `df_workflow_runs` |
| 3 | **Object Storage** | `df-documents` bucket (upload, list, download, delete) |
| 4 | **Python Edge Functions** | `docuflow-risk-analyzer` (`POST /functions/docuflow-risk-analyzer`, 8 risk rules) |
| 5 | **AI Model Gateway** | Live model catalog + grounded legal copilot chat |
| 6 | **Realtime WS** | `docuflow:reviews:*` channel registered via `/api/realtime/channels` |
| 7 | **Cron Schedules** | `docuflow-expiry-audit` (`0 9 * * *`) |
| 8 | **Secrets & Audit Logs** | Fernet-encrypted `DOCUFLOW_SIGNING_SECRET` + live function & audit logs |

---

## Modular Monorepo Structure / Cấu trúc chuẩn InsForge × Langflow

```text
docuflow-ai/
├── package.json & turbo.json & tsconfig.base.json   # Turborepo workspace root
├── packages/
│   ├── shared-schemas/                              # @docuflow-ai/shared-schemas (Zod v4 contracts)
│   └── ui/                                          # @docuflow-ai/ui (9 Light Mode primitives)
├── apps/
│   ├── api/                                         # Layered Python FastAPI + Langflow lfx engine
│   │   ├── src/core/                                # config, errors
│   │   ├── src/infra/                               # pyforge_client (8 engines), bootstrap
│   │   ├── src/engine/                              # ServiceManager, RBAC, EventManager, Components, DAG Graph
│   │   ├── src/schemas/                             # Pydantic v2 contracts
│   │   ├── src/services/                            # Domain services
│   │   ├── src/api/routes/                          # health, auth, documents, platform, workflows
│   │   └── tests/                                   # 7 pytest tests (engine + API + edge fn)
│   └── web/                                         # Feature-sliced React 19 + @xyflow/react + Zustand
│       └── src/
│           ├── features/                            # 7 slices: overview, workflows, documents, analyzer, copilot, compliance, auth
│           ├── stores/                              # Zustand stores (app, workflow)
│           ├── layout/ & router/ & lib/             # AppLayout, AppRouter, api client, EN/VI i18n
├── functions/docuflow-risk-analyzer/handler.py      # 8-rule Python Edge Function
├── openapi/                                         # OpenAPI 3.1 specs (documents, reviews, ops)
├── migrations/                                      # PostgreSQL 17 + indexes SQL
├── .agents/skills/docuflow-dev/                     # Agent development skills
├── e2e/docuflow.e2e.cjs                             # Playwright headless Chromium E2E
└── docs/screenshots/                                # 8 verified screenshots
```

---

## Quick Start / Khởi chạy nhanh

1. Ensure **PyForge v2.2.0** is running at `http://127.0.0.1:7130`.
2. Install, verify, build, and launch:

```powershell
# Frontend (React 19 + @xyflow/react + Zustand + Vitest)
npm install
npm --workspace apps/web run typecheck
npm --workspace apps/web run test
npm --workspace apps/web run build

# Backend (Layered FastAPI + Langflow lfx DAG engine + pytest)
cd apps/api
uv sync --extra dev
uv run ruff check --ignore E501 src tests
uv run pytest -v
uv run uvicorn src.main:app --host 127.0.0.1 --port 8200
```

Open **`http://127.0.0.1:8200/`** (and PyForge Admin at **`http://127.0.0.1:7130/dashboard`**).

## License

MIT — Copyright (c) 2026 Hoanganhvu123.
