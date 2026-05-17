# TieOut - Cross-Document Financial Intelligence

**Built at the Vibe-coding HACathon (Lovable x n8n x MiniMax) - April 3, 2026**

TieOut is a financial due diligence agent that builds persistent memory across documents. Upload financial files one by one, and the agent cross-references every number against everything it has seen before - flagging discrepancies that span multiple files, formats, and time periods.

> "The system remembers what it learned from your P&L when it reads your bank statement."

## What it does

1. **Upload** financial documents (Excel: P&L, Balance Sheet, AP Aging, Bank Statements)
2. **Extract** all financial entities with exact dollar amounts (deterministic parsing, no hallucinated numbers)
3. **Cross-reference** every entity against prior documents using Claude's 200K context window
4. **Flag** discrepancies where numbers from different sources don't tie out
5. **Generate** video briefings of findings via MiniMax

## Architecture

```
Excel Upload -> openpyxl (deterministic parse) -> Claude (cross-document reasoning)
                                                       |
                                         Engagement Memory (entities, cross-refs, findings)
                                                       |
                                              FastAPI REST API
```

The key design choice: **append-to-context, not vector search**. For <10 documents, Claude's 200K context window holds the full engagement memory. No embeddings, no vector DB. The LLM both reads and writes the memory on each document upload.

## Demo

The included demo data contains 4 documents for a fictional SaaS company (Acme SaaS Corp, FY2025) with 3 planted discrepancies:

| # | Discrepancy | Documents | Gap |
|---|-------------|-----------|-----|
| 1 | Revenue vs bank deposits | P&L vs Bank Statements | $400K (9.5%) |
| 2 | AP subledger vs GL | AP Aging vs Balance Sheet | $150K (75% understatement) |
| 3 | Severe AP aging concentration | AP Aging | 27% past 90 days |

## Quick start

```bash
cd tieout
uv sync
export ANTHROPIC_API_KEY="sk-..."  # or run in cached demo mode
uvicorn backend.main:app --reload
```

For demo mode without an API key (uses pre-cached responses):

```bash
TIEOUT_USE_CACHE=1 uvicorn backend.main:app --reload
```

Security defaults keep local demos simple while avoiding open public mutation routes:

- Browser CORS access is limited to localhost by default. Set `TIEOUT_ALLOWED_ORIGINS` to a comma-separated list of exact deployed frontend origins when needed.
- Set `TIEOUT_ENV=production` (or `TIEOUT_REQUIRE_API_KEY=1`) and `TIEOUT_API_KEY` before deploying publicly. In that mode, `POST /api/upload`, `POST /api/generate-video`, and `POST /api/reset` require the key as `X-API-Key` or `Authorization: Bearer`.

Then upload files via the API:

```bash
curl -X POST http://localhost:8000/api/upload -F "file=@demo_data/income_statement.xlsx"
curl -X POST http://localhost:8000/api/upload -F "file=@demo_data/balance_sheet.xlsx"
curl -X POST http://localhost:8000/api/upload -F "file=@demo_data/bank_statements.xlsx"
curl -X POST http://localhost:8000/api/upload -F "file=@demo_data/ap_aging.xlsx"
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/upload` | Upload a financial document for analysis |
| `GET` | `/api/memory` | Current engagement memory state |
| `GET` | `/api/findings` | All flagged discrepancies and observations |
| `GET` | `/api/entities` | Tracked entities with cross-document status |
| `GET` | `/api/timeline` | Chronological log of agent discoveries |
| `POST` | `/api/generate-video` | Generate MiniMax video briefing |
| `POST` | `/api/reset` | Clear memory and start fresh |

## Research

The `research/` directory contains deep-dive research that informed the architecture:

- **Agent memory patterns** - Mem0, Graphiti, Letta, structured context approaches
- **Vision document processing** - VLM comparison (Claude > GPT-4o > Gemini for tables)
- **Cross-document reasoning** - Entity linking, multi-doc QA, prompt patterns
- **Competitive landscape** - Basis, DataSnipper, Fieldguide, Trullion gap analysis

## Tech stack

- **Backend**: FastAPI + Claude API (Sonnet 4)
- **Document parsing**: openpyxl (deterministic Excel extraction)
- **AI reasoning**: Claude 200K context window for cross-document analysis
- **Video**: MiniMax video generation API
- **Python**: 3.11+, managed with uv
