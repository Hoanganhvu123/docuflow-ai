"""DocuFlow AI Python Edge Function — 8-rule contract risk analyzer.

Executed natively by PyForge Edge Functions runtime (`POST /functions/docuflow-risk-analyzer`).
"""

import re

RISK_RULES = [
    {
        "type": "Unlimited Liability",
        "severity": "critical",
        "weight": 26,
        "pattern": r"unlimited liability|no cap on liability|without limit of liability|trach nhiem vo han",
        "recommendation": "Cap aggregate liability at 12 months of fees paid under the agreement.",
    },
    {
        "type": "Auto-Renewal Trap",
        "severity": "medium",
        "weight": 12,
        "pattern": r"auto[- ]renew|automatically renew|gia han tu dong",
        "recommendation": "Require 30-day written notice reminder prior to renewal and opt-out flexibility.",
    },
    {
        "type": "Broad IP Assignment",
        "severity": "high",
        "weight": 20,
        "pattern": r"all intellectual property|assigns all right|work made for hire|irrevocable transfer|chuyen giao toan bo quyen",
        "recommendation": "Carve out pre-existing background IP and limit assignment to paid deliverables.",
    },
    {
        "type": "Unilateral Termination",
        "severity": "high",
        "weight": 16,
        "pattern": r"terminate at any time|terminate without cause|sole discretion to terminate|cham dut don phuong",
        "recommendation": "Add mutual 30-day cure period for material breach before termination.",
    },
    {
        "type": "Uncapped Penalty",
        "severity": "high",
        "weight": 18,
        "pattern": r"liquidated damages|penalty of \d+%|penalized without cap|phat vi pham",
        "recommendation": "Align penalty clauses with applicable law (e.g. 8% cap under VN Commercial Law Art. 301).",
    },
    {
        "type": "One-Sided Indemnity",
        "severity": "high",
        "weight": 16,
        "pattern": r"indemnify and hold harmless.*without limitation|solely indemnify|boi thuong thiet hai mot phia",
        "recommendation": "Make indemnification mutual and carve out third-party negligence or misuse.",
    },
    {
        "type": "Foreign Jurisdiction Lock",
        "severity": "medium",
        "weight": 10,
        "pattern": r"exclusive jurisdiction of|arbitration in .* only|governing law of delaware|state of california",
        "recommendation": "Confirm governing law and arbitration venue match both parties' operational footprint.",
    },
    {
        "type": "Missing Data Protection (DPA)",
        "severity": "medium",
        "weight": 12,
        "pattern": r"personal data|customer data|confidential information",
        "requires_absent": r"gdpr|data processing addendum|dpa|pdpl|nghi dinh 13|encryption",
        "recommendation": "Attach a Data Processing Addendum specifying encryption, retention, and breach notice SLAs.",
    },
]


def _extract_excerpt(text: str, match: re.Match) -> str:
    start = max(0, match.start() - 40)
    end = min(len(text), match.end() + 80)
    snippet = text[start:end].replace("\n", " ").strip()
    return f"...{snippet}..." if start > 0 else snippet


def handler(request: dict) -> dict:
    body = request.get("body") or {}
    if isinstance(body, str):
        text = body
    else:
        text = str(body.get("text") or body.get("content") or "")

    lower = text.lower()
    clauses = []
    score = 0

    for rule in RISK_RULES:
        m = re.search(rule["pattern"], lower, re.IGNORECASE)
        if not m:
            continue
        if "requires_absent" in rule and re.search(rule["requires_absent"], lower, re.IGNORECASE):
            continue
        score += int(rule["weight"])
        clauses.append(
            {
                "clauseType": rule["type"],
                "severity": rule["severity"],
                "excerpt": _extract_excerpt(text, m),
                "recommendation": rule["recommendation"],
            }
        )

    final_score = min(100, score)
    if final_score >= 60:
        level = "critical"
    elif final_score >= 35:
        level = "high"
    elif final_score >= 15:
        level = "medium"
    else:
        level = "low"

    summary = (
        f"Detected {len(clauses)} risk clause(s) with aggregate risk score {final_score}/100 ({level})."
        if clauses
        else "No major risk clauses detected in this draft."
    )

    return {
        "riskScore": final_score,
        "riskLevel": level,
        "clauseCount": len(clauses),
        "clauses": clauses,
        "summary": summary,
    }
