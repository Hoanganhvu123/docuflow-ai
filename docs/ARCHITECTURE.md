# Docuflow Ai — Architecture

- **Template**: `enterprise-monorepo`
- **Backend-as-a-Service**: PyForge (`http://127.0.0.1:7130`)
- **Database**: Dual-Driver (`SQLite` local dev ↔ `Supabase` Postgres 17 prod)
- **API Layer**: Python FastAPI BFF (`apps/api/`)
- **Web Layer**: React 19 + TypeScript + Vite 6 + Tailwind v4 (`apps/web/`)
