# DocuFlow AI Frontend Feature-Slice Guide

- Shared Zod contracts live in `@docuflow-ai/shared-schemas` (`packages/shared-schemas/`).
- Shared Light Mode UI primitives live in `@docuflow-ai/ui` (`packages/ui/`).
- Domain slices live in `apps/web/src/features/<domain>/{pages,components,services}/`.
- Routing lives in `apps/web/src/router/AppRouter.tsx`; shell lives in `apps/web/src/layout/`.
