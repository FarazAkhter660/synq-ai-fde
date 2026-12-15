import json
import os
from dataclasses import dataclass
from fastapi import Header, HTTPException

@dataclass(frozen=True)
class Principal:
    identity: str
    company: str
    role: str

def get_principal(authorization: str | None = Header(default=None)) -> Principal:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Bearer token required")
    try:
        tokens = json.loads(os.environ["AUTH_TOKENS"])
    except Exception:
        raise HTTPException(503, "Authentication is not configured")
    entry = tokens.get(authorization[7:])
    if not isinstance(entry, dict):
        raise HTTPException(401, "Invalid credentials")
    if entry.get("role") not in {"feed", "operations", "finance"} or not entry.get("company") or not entry.get("identity"):
        raise HTTPException(401, "Invalid credential configuration")
    return Principal(identity=entry["identity"], company=entry["company"], role=entry["role"])

def require_role(principal: Principal, role: str):
    if principal.role != role:
        raise HTTPException(403, f"{role} credentials required")
