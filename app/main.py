import hashlib
import json
import re
from fastapi import FastAPI, Depends, HTTPException
from psycopg.types.json import Jsonb
from psycopg.errors import UniqueViolation, DeadlockDetected, SerializationFailure
from .auth import Principal, get_principal, require_role
from .db import connection
from .schemas import EventIn, AnswerIn

app = FastAPI(title="Synq AI Procurement Evidence API", version="1.1.0")
PAYMENT_RE = re.compile(r"^Payment terms: net ([1-9][0-9]*) days\\.$", re.IGNORECASE)

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def business_fields(event):
    return {k: event[k] for k in ("operation", "supplier", "visibility", "excerpt") if k in event}

@app.get("/health/ready")
def readiness():
    with connection() as conn:
        conn.execute("SELECT 1").fetchone()
    return {"status": "ready", "database": "connected"}

@app.post("/events")
def ingest(body: EventIn, principal: Principal = Depends(get_principal)):
    require_role(principal, "feed")
    payload = body.model_dump(exclude_none=True)
    business = business_fields(payload)
    try:
        with connection() as conn:
            with conn.transaction():
                lock_key = int.from_bytes(hashlib.sha256(
                    f"{principal.company}:{body.document_id}".encode()
                ).digest()[:8], "big", signed=True)
                conn.execute("SELECT pg_advisory_xact_lock(%s)", (lock_key,))
                old = conn.execute(
                    "SELECT payload FROM events WHERE company=%s AND event_id=%s",
                    (principal.company, body.event_id),
                ).fetchone()
                if old:
                    if canonical(old["payload"]) != canonical(payload):
                        raise HTTPException(409, "event_id already exists with different contents")
                    return {"status": "retry", "event_id": body.event_id}
                revision = conn.execute(
                    """SELECT operation,supplier,visibility,excerpt FROM events
                       WHERE company=%s AND document_id=%s AND revision=%s""",
                    (principal.company, body.document_id, body.revision),
                ).fetchone()
                if revision:
                    if business_fields(revision) != business:
                        raise HTTPException(409, "revision already exists with different business fields")
                    return {"status": "duplicate_revision", "event_id": body.event_id}
                current = conn.execute(
                    "SELECT revision FROM documents WHERE company=%s AND document_id=%s",
                    (principal.company, body.document_id),
                ).fetchone()
                status = "stale" if current and current["revision"] > body.revision else "applied"
                conn.execute(
                    """INSERT INTO events(company,event_id,document_id,revision,operation,supplier,visibility,excerpt,payload)
                       VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (principal.company, body.event_id, body.document_id, body.revision,
                     body.operation, body.supplier, body.visibility, body.excerpt, Jsonb(payload)),
                )
                if status == "applied":
                    conn.execute(
                        """INSERT INTO documents(company,document_id,revision,operation,supplier,visibility,excerpt)
                           VALUES(%s,%s,%s,%s,%s,%s,%s)
                           ON CONFLICT(company,document_id) DO UPDATE SET
                             revision=EXCLUDED.revision, operation=EXCLUDED.operation,
                             supplier=EXCLUDED.supplier, visibility=EXCLUDED.visibility,
                             excerpt=EXCLUDED.excerpt, updated_at=now()
                           WHERE documents.revision < EXCLUDED.revision""",
                        (principal.company, body.document_id, body.revision, body.operation,
                         body.supplier, body.visibility, body.excerpt),
                    )
                return {"status": status, "event_id": body.event_id}
    except HTTPException:
        raise
    except (UniqueViolation, DeadlockDetected, SerializationFailure):
        raise HTTPException(409, "concurrent event conflict; retry with the same event_id")

@app.post("/answers")
def answer(body: AnswerIn, principal: Principal = Depends(get_principal)):
    if principal.role not in {"operations", "finance"}:
        raise HTTPException(403, "reader credentials required")
    if body.question.strip().casefold() != "what are the payment terms?":
        raise HTTPException(422, "unsupported question")
    with connection() as conn:
        docs = conn.execute(
            """SELECT document_id,revision,operation,visibility,excerpt FROM documents
               WHERE company=%s AND lower(btrim(supplier))=lower(btrim(%s))
               ORDER BY document_id""",
            (principal.company, body.supplier),
        ).fetchall()
    visible = [
        d for d in docs
        if d["operation"] == "upsert"
        and (principal.role == "finance" or d["visibility"] == "operations")
    ]
    citations = []
    for doc in visible:
        for line in (doc["excerpt"] or "").splitlines():
            candidate = line.strip()
            match = PAYMENT_RE.fullmatch(candidate)
            if match:
                citations.append({
                    "document_id": doc["document_id"],
                    "revision": doc["revision"],
                    "line": candidate,
                    "net_days": int(match.group(1)),
                })
    if not citations:
        return {"status": "insufficient_evidence", "citations": []}
    values = {c["net_days"] for c in citations}
    public_citations = [
        {k: c[k] for k in ("document_id", "revision", "line")} for c in citations
    ]
    if len(values) > 1:
        return {"status": "conflicting_evidence", "citations": public_citations}
    return {"status": "answered", "net_days": next(iter(values)), "citations": public_citations}
