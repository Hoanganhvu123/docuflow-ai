"""Sample Python Edge Function for Docuflow Ai."""

def handler(request: dict) -> dict:
    return {"ok": True, "slug": request.get("slug"), "echo": request.get("body")}
