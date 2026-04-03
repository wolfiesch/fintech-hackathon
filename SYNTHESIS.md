# Document Memory - Hackathon Synthesis & Build Plan

**Event:** Vibe-coding HACathon | Building AI for Finance
**Date:** April 3, 2026, 9:30 AM - 5:00 PM PDT
**Location:** Hanwha AI Center, 300 Grant Ave Suite 500, SF
**Sponsors:** Lovable x n8n x MiniMax

---

## The Pitch (30 seconds)

> "Every AI tool in finance treats each document as an independent event. Document Memory treats them as evidence that accumulates into a living understanding of a company's financial reality - and flags when new evidence contradicts what it already knows."

**One-liner:** "The system remembers what it learned from your P&L when it reads your bank statement."

---

## What's Genuinely Novel (from competitive research)

Three things NO existing product does:

1. **Persistent accumulating financial entity model** - grows smarter with each document (Basis, DataSnipper, Fieldguide, Rogo - none do this)
2. **Proactive cross-document discrepancy detection across heterogeneous document types** - P&L vs bank statement vs tax return (Inscribe does fraud detection in lending only; Trullion does FS version comparison only)
3. **Financial entity knowledge graph from private company documents** - FinDKG does public news; Docugami does generic docs; nobody does messy private company financials

Three things to NOT claim as novel:
- AI document extraction (DataSnipper, Extractly, 12+ others)
- Chat-with-documents (every product has this)
- Vision-based understanding (commodity VLM feature)

---

## Architecture

```
USER (uploads docs, asks questions, listens to audio)
  |
  v
LOVABLE FRONTEND (React/TS + Supabase)
  - Document upload zone (drag & drop)
  - Chat interface
  - Memory visualization (entity list, growing)
  - Audio player (MiniMax narrations)
  |
  v (webhook)
n8n ORCHESTRATION
  - Email intake: IMAP trigger -> extract attachment -> POST to backend
  - Webhook bridge: Lovable -> backend (solves CORS)
  - Audio pipeline: Summary text -> MiniMax TTS -> store URL -> return
  |
  v
FASTAPI BACKEND (Python, deployed on Railway/Render)
  /upload  - accept file, extract text (PyMuPDF/openpyxl/Claude Vision), update memory
  /ask     - assemble full memory context, call Claude, return answer
  /summary - generate summary text, trigger MiniMax TTS via n8n
  |
  v
CLAUDE API (200K context window)
  - Financial reasoning over accumulated memory
  - Cross-document discrepancy detection
  - Entity extraction and relationship mapping
```

### Memory Strategy (the key decision)

**Use append-to-context, not vector search.** For a hackathon with <10 documents, Claude's 200K context window holds everything. No embeddings, no vector DB, no retrieval pipeline. Each document gets extracted, summarized, and appended to a growing JSON memory object:

```python
memory = {
    "company": "NovaTech Solutions, Inc.",
    "documents_ingested": [
        {"type": "P&L", "period": "FY 2025", "uploaded_at": "..."},
        {"type": "Balance Sheet", "period": "Dec 31, 2025", "uploaded_at": "..."},
    ],
    "entities": {
        "revenue_fy2025": {"value": 8471600, "source": "P&L", "line": "Total Revenue"},
        "cash_dec2025": {"value": 1847300, "source": "Balance Sheet", "line": "Cash and Cash Equivalents"},
        # ... grows with each document
    },
    "relationships": [
        {"type": "should_match", "entity_a": "revenue_fy2025_pl", "entity_b": "revenue_fy2025_bs_footnote", "status": "MISMATCH", "delta": 270000},
    ],
    "discrepancies": [
        {"severity": "HIGH", "description": "Revenue transposition: P&L shows $8,471,600 but BS footnote shows $8,741,600", "documents": ["P&L", "Balance Sheet"]},
    ]
}
```

The LLM both reads AND writes this memory on each document upload. This is the "Document Memory" pattern.

---

## Tech Stack Specifics

| Component | Tool | Why |
|-----------|------|-----|
| Frontend | Lovable | Vibe-code a polished upload + chat UI in 2 hours |
| Backend | FastAPI + Claude API | Best Python PDF/Excel libs, Claude's 200K context |
| Orchestration | n8n Cloud | Email intake demo, webhook bridge, MiniMax TTS pipeline |
| Audio | MiniMax Speech-02-HD | Narrate financial findings as audio ($0.05/1K chars) |
| Database | Supabase (via Lovable) | Document metadata, memory state persistence |
| Document parsing | PyMuPDF (PDF) + openpyxl (Excel) + Claude Vision (images) | 80/20 approach per vision research |
| Deployment | Railway (backend) | Free tier, instant deploys |

---

## Time Budget (7 hours)

| Phase | Time | What to Build | Definition of Done |
|-------|------|--------------|-------------------|
| **1. Backend core** | 9:30-11:00 (1.5h) | FastAPI with /upload and /ask. PDF extraction (PyMuPDF), Excel extraction (openpyxl), image -> Claude Vision. Memory JSON structure. | Can upload a PDF, extract text, ask a question, get answer |
| **2. Frontend shell** | 11:00-12:30 (1.5h) | Lovable: document upload zone, chat interface, document list showing what's been ingested. Connect to backend via n8n webhook. | Can upload files through UI, see them in a list, chat with the agent |
| **3. Memory + discrepancy** | 12:30-2:00 (1.5h) | The core differentiator. Claude prompt engineering for: entity extraction from each doc, cross-doc relationship mapping, automatic discrepancy detection. Test with NovaTech sample docs. | Upload P&L then BS, agent catches the $270K revenue transposition |
| **4. MiniMax audio** | 2:00-2:45 (45m) | n8n flow: backend summary -> MiniMax TTS -> audio URL -> UI playback. | Can generate and play audio summary of findings |
| **5. Email intake** | 2:45-3:15 (30m) | n8n IMAP trigger: email with attachment -> extract -> POST to backend -> appears in UI. | Email a PDF, it shows up in the agent's document list |
| **6. Polish + demo prep** | 3:15-4:30 (1.25h) | Memory visualization (show entity graph growing), error handling, UI polish, rehearse demo | Demo runs smoothly end-to-end |
| **7. Demo** | 4:30-5:00 | Present | Win |

### MVP Checkpoint (Hour 4 = 1:30 PM)

By 1:30 PM, the following MUST work:
- Upload a document (PDF or Excel) through the UI
- Agent extracts and remembers key financial figures
- Upload a second document, agent cross-references
- Agent catches at least one planted discrepancy
- Audio summary plays back

Everything after 1:30 PM is polish and demo prep. If you're not at MVP by 1:30, drop email intake and MiniMax audio, focus on making the core discrepancy detection bulletproof.

---

## Demo Script (4 minutes)

### Setup (15 sec)
Open agent interface. "This agent builds persistent memory across financial documents. Each file makes it smarter."

### Step 1: Upload P&L (45 sec)
- Upload NovaTech P&L Excel
- Ask: "What can you tell me about this company?"
- Agent summarizes: $8.47M revenue, 76.4% gross margin, expanding EBITDA margins, SaaS business model
- Ask: "What's Q4 revenue growth over Q3?"
- Precise calculation

### Step 2: Upload Balance Sheet (60 sec) - FIRST AHA MOMENT
- Upload NovaTech Dec 31 BS (PDF)
- Ask: "Does anything conflict with what you've seen before?"
- **Agent catches Discrepancy A:** Revenue footnote shows $8,741,600 vs P&L's $8,471,600 - a $270K transposition error ("47" -> "74")
- *Pause.* Let audience absorb it.

### Step 3: Upload AP Aging (60 sec) - SECOND AHA MOMENT  
- Upload NovaTech AP aging Excel
- Ask: "Does the AP aging tie to the balance sheet?"
- **Agent catches Discrepancy B:** AP aging total ($341,800) is $5,400 less than BS AP ($347,200) - subledger-to-GL gap
- "This takes a QoE associate 2-3 hours. The agent did it in seconds because it remembered the balance sheet."

### Step 4: Upload Q3 Balance Sheet (45 sec) - THIRD AHA MOMENT
- Upload NovaTech Sep 30 BS (PDF)
- Ask: "Compare Q3 ending balances to Q4 comparative figures."
- **Agent catches Discrepancy C:** Q3 deferred revenue $1,247,800 but Dec 31 comparative column shows $1,274,800 - same "47"/"74" transposition pattern
- Agent notes the repeated transposition pattern, suggesting systematic copy-paste issue

### Closing (15 sec)
"Every document makes the agent smarter. It builds persistent financial memory that catches what humans miss - across files, formats, and time periods. That's Document Memory."

### Bonus (if email intake works)
"And watch - I just emailed a bank statement to docs@ourdemo.com..." [refreshes UI, bank statement appears]

---

## Sample Company: NovaTech Solutions, Inc.

Full financial data is in `guide-sample-documents.md`. Key numbers:

| Document | Key Figure | Discrepancy |
|----------|-----------|-------------|
| P&L (Excel) | FY Revenue: $8,471,600 | -- |
| Balance Sheet (PDF) | Cash: $1,847,300 / AP: $347,200 / DR: $1,389,200 | Footnote says revenue is $8,741,600 (transposition) |
| AP Aging (Excel) | Grand total: $341,800 | $5,400 less than BS AP ($347,200) |
| Q3 Balance Sheet (PDF) | Deferred Revenue: $1,247,800 | Dec 31 comparative column says $1,274,800 (transposition) |

**Discrepancy pattern:** Two transpositions swap digits "47" and "74" - suggests systematic copy-paste issue in the company's reporting. This is a realistic and impressive finding to surface.

---

## Pre-Hackathon Checklist (Tonight)

- [ ] Claim MiniMax credits (create account, submit Group ID via Feishu form)
- [ ] Join Discord, complete Get Started, introduce self in #introductions
- [ ] Create MiniMax API key at platform.minimax.io
- [ ] Test MiniMax TTS with a quick curl call
- [ ] Set up n8n Cloud account (app.n8n.cloud/register)
- [ ] Create Lovable account if don't have one
- [ ] Pre-build NovaTech sample documents (P&L Excel, BS PDFs, AP aging Excel)
- [ ] Write and test the core Claude prompt for entity extraction + discrepancy detection
- [ ] Set up FastAPI skeleton with /upload and /ask endpoints
- [ ] Test PyMuPDF and openpyxl extraction on sample docs

---

## Positioning Language

**Use:**
- "Temporal financial intelligence"
- "Accumulating understanding" 
- "Cross-document contradiction detection"
- "Financial entity memory"

**Avoid:**
- "AI document extraction" (sounds like DataSnipper)
- "Chat with your financial documents" (every hackathon has this)
- "Automated due diligence" (sounds like Rogo/F2)
- "AI accounting agent" (sounds like Basis at $1.15B)

---

## Competitive Positioning (if asked)

```
                Single-Document    Multi-Document    Temporal Memory
                Intelligence       Intelligence      + Contradiction

Extraction:     DataSnipper        ---               ---
                Extractly, Accrual

Chat/QA:        Trullion           ---               ---
                Rogo, DocuMine

Fraud:          ---                Inscribe          ---
                                   (lending only)

Audit:          Fieldguide         CaseWare          ---
                Basis              (workpapers)

Ours:           ---                ---               "Document Memory"
```

The entire industry is in the left two columns. The right column is empty.

---

## Research Files Reference

| File | Contents |
|------|----------|
| `research-agent-memory.md` | Mem0, Graphiti, Letta, structured context patterns, hackathon code examples |
| `research-vision-documents.md` | VLM comparison (Claude > GPT-4o > Gemini for tables), ColPali assessment, practical recommendation |
| `research-cross-document-reasoning.md` | Entity linking, multi-doc QA, LazyGraphRAG, prompt patterns (pending) |
| `research-competitive-landscape.md` | Full landscape: Basis, DataSnipper, Fieldguide, Trullion + gap analysis |
| `guide-tech-stack.md` | Lovable, n8n, MiniMax capabilities, FastAPI backend code, architecture diagram |
| `guide-sample-documents.md` | NovaTech financials, planted discrepancies, demo script, realism checklist |
