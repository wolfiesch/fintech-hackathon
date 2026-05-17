"""
TieOut API - Cross-document financial intelligence agent.

FastAPI backend that accepts document uploads, processes them through
the TieOut agent, and exposes the accumulated engagement memory.
"""

from __future__ import annotations

import logging
import os
from hmac import compare_digest
import traceback

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .agent import TieOutAgent
from .document_parser import extract_key_values, parse_excel
from .memory import EngagementMemory
from .minimax_video import check_minimax_status, generate_video_briefing

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="TieOut",
    description="Cross-document financial intelligence agent",
    version="0.1.0",
)

LOCAL_ENVIRONMENTS = {"local", "dev", "development", "test", "testing", "demo"}
LOCALHOST_ORIGIN_REGEX = r"^https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$"


def _split_env_list(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def _current_environment() -> str:
    return (
        os.environ.get("TIEOUT_ENV")
        or os.environ.get("APP_ENV")
        or os.environ.get("ENVIRONMENT")
        or "local"
    ).lower()


def _mutation_auth_enabled() -> bool:
    force_auth = os.environ.get("TIEOUT_REQUIRE_API_KEY", "").lower() in {"1", "true", "yes", "on"}
    return force_auth or _current_environment() not in LOCAL_ENVIRONMENTS


def _bearer_token(authorization: str | None) -> str | None:
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        return None
    return token.strip() or None


async def require_mutation_api_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    authorization: str | None = Header(default=None),
) -> None:
    """Require API-key auth for state-changing routes outside local demo use."""
    if not _mutation_auth_enabled():
        return

    expected_key = os.environ.get("TIEOUT_API_KEY", "").strip()
    if not expected_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="TIEOUT_API_KEY must be configured before enabling public mutation routes.",
        )

    provided_key = (x_api_key or "").strip() or _bearer_token(authorization)
    if not provided_key or not compare_digest(provided_key, expected_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Valid API key required.",
            headers={"WWW-Authenticate": "ApiKey"},
        )


allowed_origins = _split_env_list(os.environ.get("TIEOUT_ALLOWED_ORIGINS", ""))

# Default to localhost-only browser access; deployments can opt into exact origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=None if allowed_origins else LOCALHOST_ORIGIN_REGEX,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type", "X-API-Key"],
)

# Global state - single engagement per server instance
memory = EngagementMemory(company="Acme SaaS Corp", period="FY2025")
agent = TieOutAgent(memory=memory)


@app.get("/")
async def root():
    return {
        "name": "TieOut",
        "tagline": "Cross-document financial intelligence",
        "status": "running",
        "documents_processed": len(memory.documents_processed),
        "findings_count": len(memory.findings),
    }


@app.post("/api/upload", dependencies=[Depends(require_mutation_api_key)])
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a financial document for analysis.

    The agent extracts entities, cross-references against prior documents,
    and flags any discrepancies. Returns the analysis and updated memory.
    """
    if not file.filename:
        return JSONResponse(status_code=400, content={"error": "No filename provided"})

    file_bytes = await file.read()
    doc_name = file.filename

    # Determine document type from filename for better prompting
    name_lower = doc_name.lower()
    if "income" in name_lower or "p&l" in name_lower or "pnl" in name_lower or "profit" in name_lower:
        doc_label = "Income Statement (P&L)"
    elif "balance" in name_lower or "bs" in name_lower:
        doc_label = "Balance Sheet"
    elif "bank" in name_lower:
        doc_label = "Bank Statements"
    elif "aging" in name_lower or "ap_" in name_lower or "payable" in name_lower:
        doc_label = "AP Aging Report"
    else:
        doc_label = doc_name

    logger.info(f"Uploading document: {doc_name} -> {doc_label}")

    # Parse the Excel file deterministically
    try:
        parsed = parse_excel(file_bytes, doc_name)
    except Exception as e:
        logger.error(f"Excel parse error: {e}")
        return JSONResponse(
            status_code=400,
            content={"error": f"Failed to parse Excel file: {e}"},
        )

    # Extract key values for deterministic accuracy
    raw_values = extract_key_values(parsed)

    # Process through the agent
    try:
        analysis = await agent.process_document(
            doc_name=doc_label,
            doc_content=parsed["raw_text"],
            raw_values=raw_values,
        )
    except Exception as e:
        logger.error(f"Agent error: {traceback.format_exc()}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Agent processing failed: {e}"},
        )

    return {
        "document": doc_label,
        "analysis": analysis,
        "memory": memory.to_dict(),
    }


@app.get("/api/memory")
async def get_memory():
    """Return the current engagement memory state."""
    return memory.to_dict()


@app.get("/api/findings")
async def get_findings():
    """Return all flagged findings/discrepancies."""
    return {
        "total": len(memory.findings),
        "discrepancies": [f.to_dict() for f in memory.get_discrepancies()],
        "all_findings": [f.to_dict() for f in memory.findings],
    }


@app.get("/api/timeline")
async def get_timeline():
    """Return chronological log of what the agent learned."""
    return {
        "events": [t.to_dict() for t in memory.timeline],
        "documents_processed": memory.documents_processed,
    }


@app.get("/api/entities")
async def get_entities():
    """Return all tracked entities and their cross-document status."""
    entities = {k: v.to_dict() for k, v in memory.entities.items()}
    discrepancy_count = sum(1 for v in memory.entities.values() if v.status == "discrepancy")
    consistent_count = sum(1 for v in memory.entities.values() if v.status == "consistent")
    pending_count = sum(1 for v in memory.entities.values() if v.status == "pending")

    return {
        "entities": entities,
        "summary": {
            "total": len(entities),
            "discrepancy": discrepancy_count,
            "consistent": consistent_count,
            "pending": pending_count,
        },
    }


@app.post("/api/generate-video", dependencies=[Depends(require_mutation_api_key)])
async def generate_video():
    """Trigger MiniMax video briefing of findings."""
    status = await check_minimax_status()
    if not status["available"]:
        return JSONResponse(
            status_code=503,
            content={
                "error": "MiniMax not available",
                "reason": status["reason"],
                "findings_text": agent.get_findings_summary(),
            },
        )

    findings_text = agent.get_findings_summary()
    result = await generate_video_briefing(
        findings_text=findings_text,
        company=memory.company,
    )
    return result


@app.post("/api/reset", dependencies=[Depends(require_mutation_api_key)])
async def reset_engagement():
    """Clear memory and start a new engagement."""
    memory.reset()
    memory.company = "Acme SaaS Corp"
    memory.period = "FY2025"
    return {"status": "reset", "message": "Engagement memory cleared."}


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    minimax = await check_minimax_status()
    return {
        "status": "healthy",
        "minimax": minimax,
        "documents_processed": len(memory.documents_processed),
    }
