# DocuFlow AI Backend Layer Guide

- `src/core/`: Settings and domain exceptions.
- `src/infra/`: Async PyForge 8-engine HTTP client (`pyforge_client.py`) and idempotent bootstrap (`bootstrap.py`).
- `src/schemas/`: Pydantic v2 request/response contracts.
- `src/services/`: Pure orchestration per domain (`document_service`, `analyzer_service`, `copilot_service`, `compliance_service`).
- `src/api/routes/`: Thin FastAPI routers mounted by `src/main.py`.
