"""Idempotent startup provisioning for all 8 PyForge engines used by DocuFlow AI."""

from __future__ import annotations

import secrets
import uuid

from src.core.config import (
    CLAUSES_TABLE,
    COMMENTS_TABLE,
    DEMO_EMAIL,
    DEMO_NAME,
    DOCUMENTS_TABLE,
    EXPIRY_SCHEDULE_NAME,
    REALTIME_CHANNEL_PATTERN,
    REVIEWS_TABLE,
    RISK_FUNCTION_SLUG,
    SIGNING_SECRET_KEY,
    STORAGE_BUCKET,
    settings,
)
from src.infra.pyforge_client import PyForgeClient

SEED_CONTRACTS = [
    {
        "title": "Enterprise SaaS Master Services Agreement (MSA)",
        "doc_type": "MSA",
        "counterparty": "Acme Cloud Holdings Inc.",
        "status": "flagged",
        "storage_key": "enterprise-saas-msa.md",
        "content": (
            "# Enterprise SaaS Master Services Agreement\n\n"
            "1. **Term & Renewal**: This agreement shall automatically renew for successive 12-month terms unless notice is given 60 days prior.\n"
            "2. **Liability**: Vendor accepts unlimited liability for all direct and indirect damages arising from service downtime.\n"
            "3. **Termination**: Customer may terminate at any time for convenience with zero early-termination fee.\n"
            "4. **Governing Law**: Exclusive jurisdiction of the State of Delaware courts.\n"
        ),
    },
    {
        "title": "Data Processing Addendum (GDPR & Decree 13)",
        "doc_type": "DPA",
        "counterparty": "Nordic Analytics GmbH",
        "status": "approved",
        "storage_key": "data-processing-addendum.md",
        "content": (
            "# Data Processing Addendum (DPA)\n\n"
            "1. **Protection**: All personal data is protected under GDPR and Decree 13/2023/ND-CP using AES-256 encryption at rest and TLS 1.3 in transit.\n"
            "2. **Breach Notice**: Processor notifies Controller within 48 hours of confirming any security incident.\n"
            "3. **Retention**: Customer data is permanently purged within 30 days of contract termination.\n"
        ),
    },
    {
        "title": "Mutual NDA & IP Assignment Draft",
        "doc_type": "NDA",
        "counterparty": "VectorLabs Studio",
        "status": "in_review",
        "storage_key": "mutual-nda-ip-draft.md",
        "content": (
            "# Mutual Confidentiality & Development Draft\n\n"
            "1. **Confidential Information**: Both parties protect non-public technical specifications and customer data.\n"
            "2. **IP Rights**: Consultant assigns all right, title, and interest in all intellectual property created during the engagement as work made for hire.\n"
            "3. **Penalties**: Any breach triggers a penalty of 20% of total contract value.\n"
        ),
    },
]


async def bootstrap_docuflow(client: PyForgeClient) -> None:
    """Provision DB tables, Storage bucket, Python Edge Function, Realtime, Schedule & Secret."""
    existing_tables = set(await client.list_tables())

    if DOCUMENTS_TABLE not in existing_tables:
        await client.create_table(
            DOCUMENTS_TABLE,
            [
                {"columnName": "title", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "doc_type", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "counterparty", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "status", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "risk_score", "type": "integer", "isNullable": False, "isUnique": False},
                {"columnName": "risk_level", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "storage_key", "type": "string", "isNullable": True, "isUnique": False},
                {"columnName": "content", "type": "string", "isNullable": True, "isUnique": False},
                {"columnName": "owner_email", "type": "string", "isNullable": True, "isUnique": False},
            ],
        )

    if CLAUSES_TABLE not in existing_tables:
        await client.create_table(
            CLAUSES_TABLE,
            [
                {"columnName": "document_id", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "clause_type", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "severity", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "excerpt", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "recommendation", "type": "string", "isNullable": False, "isUnique": False},
            ],
        )

    if REVIEWS_TABLE not in existing_tables:
        await client.create_table(
            REVIEWS_TABLE,
            [
                {"columnName": "document_id", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "risk_score", "type": "integer", "isNullable": False, "isUnique": False},
                {"columnName": "risk_level", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "summary", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "runtime", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "duration_ms", "type": "float", "isNullable": False, "isUnique": False},
            ],
        )

    if COMMENTS_TABLE not in existing_tables:
        await client.create_table(
            COMMENTS_TABLE,
            [
                {"columnName": "document_id", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "author", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "body", "type": "string", "isNullable": False, "isUnique": False},
            ],
        )

    if "df_workflow_runs" not in existing_tables:
        await client.create_table(
            "df_workflow_runs",
            [
                {"columnName": "workflow_name", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "document_id", "type": "string", "isNullable": True, "isUnique": False},
                {"columnName": "status", "type": "string", "isNullable": False, "isUnique": False},
                {"columnName": "total_duration_ms", "type": "float", "isNullable": False, "isUnique": False},
                {"columnName": "risk_score", "type": "integer", "isNullable": False, "isUnique": False},
                {"columnName": "node_count", "type": "integer", "isNullable": False, "isUnique": False},
                {"columnName": "trace_json", "type": "string", "isNullable": True, "isUnique": False},
            ],
        )

    # Engine 3: Storage bucket
    buckets = {str(b.get("name")) for b in await client.list_buckets()}
    if STORAGE_BUCKET not in buckets:
        await client.create_bucket(STORAGE_BUCKET, is_public=True)

    # Engine 4: Deploy Python Edge Function
    if settings.edge_fn_path.is_file():
        code = settings.edge_fn_path.read_text(encoding="utf-8")
        await client.upsert_function(
            slug=RISK_FUNCTION_SLUG,
            name="DocuFlow Risk Analyzer",
            description="8-rule legal contract risk scanner executed natively in Python",
            code=code,
        )

    # Engine 6: Realtime channel
    await client.ensure_channel(
        REALTIME_CHANNEL_PATTERN,
        "Live contract review & clause annotation events for DocuFlow AI",
    )

    # Engine 7: Cron schedule
    await client.ensure_schedule(
        name=EXPIRY_SCHEDULE_NAME,
        cron_schedule="0 9 * * *",
        function_url=f"{client.base_url}/functions/{RISK_FUNCTION_SLUG}",
        http_method="POST",
    )

    # Engine 8: Encrypted secret
    await client.ensure_secret(SIGNING_SECRET_KEY, f"df_sig_{secrets.token_hex(16)}")

    # Seed sample contracts & run live Edge Function analysis on first startup
    existing_docs = await client.list_records(DOCUMENTS_TABLE, limit=5)
    if not existing_docs:
        for item in SEED_CONTRACTS:
            doc_id = str(uuid.uuid4())
            await client.upload_object(
                STORAGE_BUCKET,
                item["storage_key"],
                item["content"].encode("utf-8"),
                "text/markdown",
            )
            fn_resp = await client.invoke_function(
                RISK_FUNCTION_SLUG, {"text": item["content"], "title": item["title"]}
            )
            result = fn_resp.get("result") or {}
            score = int(result.get("riskScore", 0))
            level = str(result.get("riskLevel", "low"))
            await client.create_records(
                DOCUMENTS_TABLE,
                [
                    {
                        "id": doc_id,
                        "title": item["title"],
                        "doc_type": item["doc_type"],
                        "counterparty": item["counterparty"],
                        "status": item["status"],
                        "risk_score": score,
                        "risk_level": level,
                        "storage_key": item["storage_key"],
                        "content": item["content"],
                        "owner_email": DEMO_EMAIL,
                    }
                ],
            )
            clauses = result.get("clauses") or []
            if clauses:
                await client.create_records(
                    CLAUSES_TABLE,
                    [
                        {
                            "document_id": doc_id,
                            "clause_type": c["clauseType"],
                            "severity": c["severity"],
                            "excerpt": c["excerpt"],
                            "recommendation": c["recommendation"],
                        }
                        for c in clauses
                    ],
                )
            await client.create_records(
                REVIEWS_TABLE,
                [
                    {
                        "document_id": doc_id,
                        "risk_score": score,
                        "risk_level": level,
                        "summary": str(result.get("summary", "")),
                        "runtime": str(fn_resp.get("runtime", "python")),
                        "duration_ms": float(fn_resp.get("durationMs", 0)),
                    }
                ],
            )
            await client.create_records(
                COMMENTS_TABLE,
                [
                    {
                        "document_id": doc_id,
                        "author": DEMO_NAME,
                        "body": f"Initial automated risk scan complete ({score}/100 · {level}).",
                    }
                ],
            )
