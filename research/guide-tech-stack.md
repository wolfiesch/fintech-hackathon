# Document Memory - Fintech Hackathon Implementation Guide

**Date**: April 3, 2026  
**Duration**: 7 hours  
**Sponsors**: Lovable, n8n, MiniMax  
**Concept**: A financial AI agent that ingests documents (PDFs, images, Excel), builds a growing structured "memory" across all of them, and answers questions with full cross-document context. MiniMax narrates findings as audio summaries.

---

## Table of Contents

1. [Lovable - AI App Builder](#1-lovable---ai-app-builder)
2. [n8n - Workflow Automation](#2-n8n---workflow-automation)
3. [MiniMax - Multimodal AI](#3-minimax---multimodal-ai)
4. [Backend Options](#4-backend-options)
5. [Recommended Architecture](#5-recommended-architecture)
6. [Time Budget](#6-time-budget---7-hour-breakdown)
7. [Code Snippets & Prompts](#7-code-snippets--prompts)
8. [Risk Mitigation](#8-risk-mitigation)

---

## 1. Lovable - AI App Builder

### What It Is

Lovable is a vibe-coding platform: you describe what you want in natural language, and it generates a full-stack React/TypeScript web application with Supabase backend, authentication, and deployment - all from chat prompts. No manual coding required for the happy path.

### What You Can Build in a Few Hours

Based on hackathon reports, Lovable handles these well within a 2-3 hour window:

- **Landing pages and onboarding flows** - comes out looking professional
- **CRUD applications** - work out of the box
- **Chat interfaces** - real-time messaging with Supabase subscriptions
- **File upload UIs** - via Supabase Storage (50MB per file on free tier)
- **Dashboard layouts** - tables, cards, charts with Recharts
- **Authentication** - Supabase Auth with email/password or OAuth

One hackathon team built a functional marketplace prototype with user profiles, listings, and messaging in about 6 hours.

### Supabase Integration (Critical for This Project)

Lovable has native Supabase integration. When you prompt it to "add a database," it will:

1. Create Supabase tables via the built-in connection
2. Set up Row Level Security policies
3. Wire up real-time subscriptions (for live chat updates)
4. Configure file storage buckets (for document uploads)

This is a major accelerator. The entire backend - auth, database, file storage, real-time - comes pre-wired.

### Limitations to Plan Around

| Limitation | Impact on This Project | Mitigation |
|---|---|---|
| **Complex logic confuses the AI** | AI processing pipeline is too complex for Lovable | Build AI/processing as a separate backend; Lovable is the UI shell only |
| **Debugging is painful** | When the chat UI breaks, fixing it via prompts is slow | Keep the UI simple; avoid deeply nested state |
| **Credit consumption is unpredictable** | Iterating on fixes burns credits fast | Get it right in fewer prompts; be specific, not exploratory |
| **Web apps only** | Fine for this project | N/A |
| **AI "hallucinations"** | May generate plausible but broken code | Test each feature immediately after prompting |
| **No fine-grained control** | Hard to customize specific component behavior | Accept Lovable's defaults for styling; focus prompts on functionality |

### Verdict for This Hackathon

Use Lovable exclusively for the **frontend shell**: document upload UI, chat interface, document list/memory view, and audio playback. Do NOT ask Lovable to handle AI processing, document parsing, or complex orchestration. That lives in a separate backend.

---

## 2. n8n - Workflow Automation

### What It Is

n8n is a visual workflow automation platform with 500+ native integrations. It connects services via a drag-and-drop canvas. Workflows are triggered by webhooks, schedules, or events, and can call APIs, transform data, and route logic.

### How to Use n8n in This Project

n8n serves as the **orchestration glue** between the Lovable frontend, the AI backend, and MiniMax. Three high-value flows:

#### Flow 1: Document Intake via Email (Demo-Worthy)

```
Email Trigger (IMAP) --> Extract Attachment --> POST to Backend API --> Store in Supabase --> Notify UI
```

- n8n monitors an inbox (e.g., `docs@yourdemo.com`)
- When an email with a PDF/Excel attachment arrives, n8n extracts it
- Forwards the file to your processing backend via HTTP POST
- Stores metadata in Supabase
- This is a wow-factor demo moment: "Email me a financial statement and the agent remembers it"

#### Flow 2: Webhook Bridge (Core Plumbing)

```
Lovable UI --> Webhook (n8n) --> Call Claude/Backend API --> Return response --> UI updates
```

- If Lovable can't directly call your AI backend (CORS, auth complexity), n8n acts as a middleware webhook
- The Lovable frontend POSTs to n8n's webhook URL
- n8n calls your Claude API / processing endpoint
- Returns the response to the frontend
- This avoids Lovable needing to handle complex API auth or streaming

#### Flow 3: Audio Summary Generation

```
Backend produces summary text --> n8n Webhook --> Call MiniMax TTS API --> Store audio URL --> Return to UI
```

- When the AI generates a financial summary, trigger an n8n workflow
- n8n calls MiniMax Speech API to generate an audio narration
- Stores the audio file and returns the URL
- The Lovable UI plays it back

### Fastest Setup Path

**Use n8n Cloud** (not self-hosted). For a hackathon, self-hosting wastes time.

1. Sign up at `app.n8n.cloud/register` - free tier available
2. Create a new workflow
3. Add a Webhook node - you get a production URL immediately
4. Test with `curl -X POST <webhook-url> -d '{"test": true}'`
5. Chain additional nodes (HTTP Request, Code, etc.)

The webhook URL is live in under 5 minutes.

### n8n RAG Templates

n8n has 610+ AI RAG workflow templates. Relevant ones:

- **RAG Starter Template** - form trigger + vector store + OpenAI, zero-setup
- **Company Knowledge Base Agent** - Supabase vector search, auto-indexes docs from Google Drive
- **Document Processing Pipeline** - PDF loader nodes into vector store

You can import a template and modify it faster than building from scratch.

### Key n8n Nodes for This Project

| Node | Purpose |
|---|---|
| **Webhook** | Receive requests from Lovable UI |
| **HTTP Request** | Call Claude API, MiniMax API |
| **Code** | Custom JavaScript for data transformation |
| **Supabase** | Read/write document metadata and memory |
| **Email Trigger (IMAP)** | Monitor inbox for document attachments |
| **Binary Data** | Handle file uploads and attachments |
| **AI Agent** | Built-in agent node with tool-use support |

---

## 3. MiniMax - Multimodal AI

### Company and Models Overview

MiniMax is a Chinese AI company building multimodal foundation models across text, speech, video, image, and music. Their API platform is at `platform.minimax.io`.

### Models Relevant to This Project

| Model | Capability | Use in This Project |
|---|---|---|
| **MiniMax M2.5** | LLM, 200K context window | Could serve as a secondary LLM (but Claude is stronger for financial reasoning) |
| **Speech-02-HD** | Text-to-speech, 40+ languages, 100+ voices | **PRIMARY USE**: Narrate financial findings as audio |
| **Speech-02-Turbo** | Faster TTS, slightly lower quality | Alternative if latency matters for demo |
| **Hailuo Video (Standard/Pro)** | Text-to-video generation | Stretch goal: generate a short video summary of findings |
| **Image Generation** | Text-to-image | Could generate charts/visuals (stretch goal) |

### Text-to-Speech API (Primary Integration)

This is the killer integration for the hackathon. Upload a financial document, the AI analyzes it, and MiniMax narrates the key findings.

**Endpoint**: `https://api.minimax.io/v1/t2a_v2`

**Capabilities**:
- Synchronous: up to 10,000 characters per request
- Asynchronous: up to 1,000,000 characters per request
- 100+ system voices + voice cloning
- Customizable pitch, speed, volume, bitrate, sample rate
- 40+ languages
- Learned from real dialogue data - natural prosody and pacing

**Pricing**: ~$0.05 per 1,000 characters (HD) / ~$0.03 per 1,000 characters (Turbo). A 500-word financial summary costs roughly $0.15.

**API Example**:

```python
import requests

url = "https://api.minimax.io/v1/t2a_v2"
headers = {
    "Authorization": f"Bearer {MINIMAX_API_KEY}",
    "Content-Type": "application/json"
}
payload = {
    "model": "speech-02-hd",
    "text": "Revenue increased 12% year-over-year to $4.2 million, "
            "driven primarily by new client acquisitions in Q3...",
    "voice_setting": {
        "voice_id": "English_Male_1",  # or a cloned voice
        "speed": 1.0,
        "vol": 1.0,
        "pitch": 0
    },
    "audio_setting": {
        "sample_rate": 24000,
        "bitrate": 128000,
        "format": "mp3"
    }
}
response = requests.post(url, json=payload, headers=headers)
# response contains audio data or a URL to the generated audio
```

### Getting API Access

1. Go to `platform.minimax.io`
2. Sign up with email
3. Navigate to API Keys in left sidebar
4. Create a new secret key
5. New accounts get free trial credits (check current amount at signup)

Free trial credits should be more than enough for a hackathon.

### MCP Server (Bonus)

MiniMax has an official MCP server (`MiniMax-AI/MiniMax-MCP` on GitHub) that exposes TTS, voice cloning, video generation, and image generation as MCP tools. If you're using Claude Desktop or another MCP client during development, you can call MiniMax directly from your AI assistant.

---

## 4. Backend Options

The backend handles the hard part: parsing documents, extracting content, building memory, and answering questions. Here are the viable options ranked by hackathon speed.

### Option A: FastAPI + Claude API (RECOMMENDED)

**Why**: Fastest to a working AI backend. Python has the best libraries for PDF/Excel parsing. Claude's 200K context window can hold many documents' worth of extracted text.

```
FastAPI server
  /upload    - accepts file, extracts text, stores in memory
  /ask       - accepts question, assembles context from memory, calls Claude
  /summarize - generates summary, optionally calls MiniMax for audio
```

**Stack**:
- **FastAPI** - async Python web framework, auto-generates OpenAPI docs
- **Claude API** (Anthropic SDK) - financial reasoning, question answering
- **PyMuPDF (fitz)** or **pdfplumber** - PDF text extraction
- **openpyxl** - Excel parsing
- **Pillow + Claude Vision** - image/receipt understanding (send images directly to Claude)
- **Supabase Python client** - store document metadata + memory state

**Memory Strategy**: The simplest approach that works for a hackathon is **append-to-context**. Each document gets extracted to text, summarized, and stored. When the user asks a question, concatenate all document summaries + relevant raw text into Claude's context window. Claude's 200K tokens can hold roughly 50-80 pages of financial data.

For a more sophisticated approach, use **Supabase pgvector** for semantic search: embed document chunks, retrieve the most relevant ones per query, and pass those to Claude.

**Setup time**: ~45 minutes to a working `/upload` + `/ask` flow.

### Option B: Next.js + Vercel AI SDK

**Why**: If you want a single codebase for frontend + backend. The Vercel AI SDK has built-in streaming, tool use, and Claude integration.

**Downside**: Document parsing in Node.js is weaker than Python. You'd need `pdf-parse` (less capable than PyMuPDF) and `xlsx` for Excel. Image understanding still works via Claude Vision.

**Setup time**: ~60 minutes, but more friction on document parsing.

### Option C: n8n as the Entire Backend

**Why**: Zero code. Use n8n's AI Agent node + document loader nodes + Supabase integration.

**Downside**: Less control over memory management. Harder to debug. Slower iteration when you need custom logic.

**Setup time**: ~30 minutes for a basic flow, but customization takes longer.

### Recommendation

**Use Option A (FastAPI + Claude)** for the AI backend, **Lovable** for the frontend, and **n8n** for the email intake + MiniMax TTS orchestration. This gives you the best tool for each job and avoids forcing any one tool to do something it's bad at.

---

## 5. Recommended Architecture

### System Diagram

```
+--------------------------------------------------+
|                   USER                            |
|  (uploads docs, asks questions, listens to audio) |
+--------------------------------------------------+
           |                    ^
           v                    |
+--------------------------------------------------+
|           LOVABLE FRONTEND                        |
|  (React/TS + Supabase)                           |
|                                                   |
|  Components:                                      |
|  - Document Upload Zone (drag & drop)             |
|  - Chat Interface (ask questions)                 |
|  - Document Memory List (what the agent knows)    |
|  - Audio Player (MiniMax narrations)              |
|  - Summary Dashboard                              |
+--------------------------------------------------+
           |                    ^
           | POST /upload       | GET /documents
           | POST /ask          | SSE /stream
           | POST /summarize    |
           v                    |
+--------------------------------------------------+
|           FASTAPI BACKEND                         |
|  (Python, deployed on Railway/Render/Fly)         |
|                                                   |
|  /upload:                                         |
|    1. Receive file                                |
|    2. Extract text (PyMuPDF/openpyxl/Claude Vision)|
|    3. Generate summary via Claude                 |
|    4. Store extracted text + summary in Supabase  |
|    5. Update document memory index                |
|                                                   |
|  /ask:                                            |
|    1. Receive question                            |
|    2. Retrieve relevant docs from memory          |
|    3. Assemble context (summaries + raw chunks)   |
|    4. Call Claude with full context               |
|    5. Stream response back to frontend            |
|                                                   |
|  /summarize:                                      |
|    1. Generate text summary via Claude            |
|    2. Call MiniMax TTS for audio narration         |
|    3. Store audio URL in Supabase                 |
|    4. Return summary + audio URL                  |
+--------------------------------------------------+
           |              |              |
           v              v              v
+----------------+ +-------------+ +------------------+
|  CLAUDE API    | | SUPABASE    | | MINIMAX API      |
|  (Anthropic)   | |             | |                  |
|                | | - Auth      | | - Speech-02-HD   |
| - Text analysis| | - Postgres  | |   (TTS)          |
| - Q&A          | | - Storage   | |                  |
| - Summarization| |   (files)   | | - Video Gen      |
| - Vision (imgs)| | - Realtime  | |   (stretch)      |
+----------------+ +-------------+ +------------------+
                         ^
                         |
+--------------------------------------------------+
|              n8n WORKFLOWS                        |
|                                                   |
|  Flow 1: Email --> Extract Attachment -->          |
|           POST to /upload --> Update Supabase      |
|                                                   |
|  Flow 2: Webhook relay (if needed for CORS)       |
|                                                   |
|  Flow 3: Summary text --> MiniMax TTS -->          |
|           Store audio --> Return URL               |
+--------------------------------------------------+
```

### Data Flow

1. **Document Upload**: User drags a PDF into Lovable UI -> file goes to Supabase Storage -> backend `/upload` is called -> text extracted -> Claude summarizes -> summary + extracted text stored in Supabase `documents` table
2. **Email Intake** (n8n): Email with attachment arrives -> n8n extracts file -> POSTs to backend `/upload` -> same pipeline as above
3. **Question Answering**: User types question in chat -> frontend calls `/ask` -> backend retrieves all document summaries from Supabase -> assembles context -> Claude answers -> response streamed to chat
4. **Audio Summary**: User clicks "Narrate" -> frontend calls `/summarize` -> Claude generates summary text -> MiniMax converts to speech -> audio URL returned -> user presses play

### Memory Model

```
Supabase Table: documents
+----+----------+----------------+------------------+------------+--------+
| id | filename | extracted_text | summary          | created_at | type   |
+----+----------+----------------+------------------+------------+--------+
| 1  | q3.pdf   | "Revenue..."   | "Q3 rev up 12%"  | ...        | pdf    |
| 2  | bs.xlsx  | "Assets..."    | "Total assets $X" | ...       | excel  |
+----+----------+----------------+------------------+------------+--------+

Supabase Table: memory_context
+----+-------------+------------------+-------------------+
| id | document_id | key_facts        | entities          |
+----+-------------+------------------+-------------------+
| 1  | 1           | ["rev: $4.2M"..] | ["Acme Corp"...]  |
| 2  | 2           | ["assets: $10M"] | ["Acme Corp"...]  |
+----+-------------+------------------+-------------------+

Supabase Table: audio_summaries
+----+-------------+------------------+-----------+
| id | document_id | audio_url        | voice_id  |
+----+-------------+------------------+-----------+
| 1  | 1           | /storage/audio/1 | Male_1    |
+----+-------------+------------------+-----------+
```

The "memory" is the growing collection of extracted text + structured key facts across all documents. When the user asks a question, the backend:

1. Loads all `summary` fields (compact - fits in context easily)
2. If needed, loads `extracted_text` for the most relevant documents
3. Passes everything to Claude as system context

This is a poor-man's RAG that works because Claude's context window is huge. For a hackathon, this beats spending 2 hours setting up vector embeddings.

---

## 6. Time Budget - 7-Hour Breakdown

### Hour 0-1: Foundation (CRITICAL PATH)

| Task | Owner | Time |
|---|---|---|
| Set up Supabase project (database + storage + auth) | Person A | 15 min |
| Create FastAPI skeleton with `/upload`, `/ask`, `/summarize` stubs | Person A | 20 min |
| Deploy FastAPI to Railway/Render (get a live URL) | Person A | 15 min |
| Prompt Lovable: "Build a document upload app with chat" (see prompt below) | Person B | 10 min |
| Get n8n Cloud account, create first webhook workflow | Person B | 15 min |
| Get MiniMax API key from platform.minimax.io | Person B | 10 min |
| Wire Lovable frontend to Supabase (native integration) | Person B | 15 min |

**End of Hour 1**: You have a deployed backend skeleton, a Lovable frontend with file upload and chat UI, Supabase wired to both, and API keys for Claude + MiniMax.

### Hour 1-3: Core Pipeline (MVP)

| Task | Owner | Time |
|---|---|---|
| Implement `/upload` - PDF text extraction with PyMuPDF | Person A | 30 min |
| Implement `/upload` - Excel parsing with openpyxl | Person A | 20 min |
| Implement `/upload` - Image handling via Claude Vision | Person A | 20 min |
| Implement `/ask` - load all summaries, call Claude, return answer | Person A | 30 min |
| Lovable: wire upload button to backend `/upload` | Person B | 15 min |
| Lovable: wire chat to backend `/ask` | Person B | 15 min |
| Lovable: display document list from Supabase | Person B | 15 min |
| Test end-to-end: upload a PDF, ask a question about it | Both | 15 min |

**End of Hour 3**: You can upload a PDF, the AI extracts and remembers it, and you can ask questions about it. This is the MVP.

### Hour 3-4: MVP Hardening + MiniMax Audio

| Task | Owner | Time |
|---|---|---|
| Implement `/summarize` - Claude generates summary text | Person A | 15 min |
| Implement MiniMax TTS call in `/summarize` | Person A | 20 min |
| Store audio in Supabase Storage, return URL | Person A | 10 min |
| Lovable: add "Narrate Summary" button + audio player | Person B | 15 min |
| Fix bugs from Hour 1-3 testing | Both | Ongoing |

**End of Hour 4**: MVP is solid. Upload documents, ask questions, hear audio summaries. THIS IS THE MINIMUM VIABLE DEMO.

### Hour 4-5.5: n8n + Polish

| Task | Owner | Time |
|---|---|---|
| n8n: Build email intake workflow (IMAP trigger -> extract attachment -> POST /upload) | Person B | 30 min |
| n8n: Test with a real email containing a financial PDF | Person B | 15 min |
| Backend: multi-document cross-referencing ("compare Q2 vs Q3") | Person A | 30 min |
| Lovable: polish - loading states, error handling, better layout | Person B | 20 min |
| Backend: structured memory extraction (key facts, entities, numbers) | Person A | 25 min |

**End of Hour 5.5**: Email intake works. Cross-document questions work. UI is polished.

### Hour 5.5-6.5: Stretch Goals (Pick 1-2)

| Stretch Goal | Complexity | Wow Factor |
|---|---|---|
| **Memory visualization** - show what the agent "knows" as a structured view | Medium | High |
| **MiniMax video** - generate a short video explainer of findings | Medium | Very High |
| **Voice cloning** - clone a "CFO voice" for narrations | Low | Medium |
| **n8n Slack/Discord notification** - alert when new doc processed | Low | Medium |
| **Trend detection** - "revenue is declining across these 3 statements" | Medium | High |
| **Export to PDF** - generate a formatted analysis report | Medium | Medium |

### Hour 6.5-7: Demo Prep

| Task | Time |
|---|---|
| Prepare 3-4 sample financial documents (real or synthetic) | 10 min |
| Script the demo flow: upload -> ask -> narrate -> email intake | 10 min |
| Do a full dry run of the demo | 10 min |
| Fix any last-minute issues | Remaining |

---

## 7. Code Snippets & Prompts

### Lovable Initial Prompt

Use this as your first prompt in Lovable to generate the frontend:

```
Build a financial document analysis app called "Document Memory" with these features:

1. A clean, professional dashboard with a dark sidebar
2. A document upload area that accepts PDF, Excel (.xlsx), and image files via drag-and-drop
3. A chat interface on the right side where users can ask questions about their uploaded documents
4. A document list in the sidebar showing all uploaded files with their names and upload dates
5. An audio player component that can play MP3 audio summaries
6. A "Memory" section that shows key facts the AI has extracted from documents
7. Use Supabase for authentication, database, and file storage
8. Color scheme: deep blue (#1a1f36) sidebar, white content area, green (#10b981) accent for buttons
```

### FastAPI Skeleton

```python
# main.py
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import anthropic
import fitz  # PyMuPDF
import openpyxl
import io
import requests
from supabase import create_client

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

claude = anthropic.Anthropic()
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- Document Upload ---

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    content = await file.read()
    filename = file.filename

    # Extract text based on file type
    if filename.endswith(".pdf"):
        text = extract_pdf(content)
    elif filename.endswith(".xlsx"):
        text = extract_excel(content)
    else:
        # Images: use Claude Vision
        text = extract_image(content, file.content_type)

    # Summarize with Claude
    summary = summarize(text, filename)

    # Store in Supabase
    doc_id = store_document(filename, text, summary)

    return {"id": doc_id, "filename": filename, "summary": summary}


def extract_pdf(content: bytes) -> str:
    doc = fitz.open(stream=content, filetype="pdf")
    return "\n".join(page.get_text() for page in doc)


def extract_excel(content: bytes) -> str:
    wb = openpyxl.load_workbook(io.BytesIO(content), data_only=True)
    lines = []
    for sheet in wb.sheetnames:
        ws = wb[sheet]
        lines.append(f"\n--- Sheet: {sheet} ---")
        for row in ws.iter_rows(values_only=True):
            lines.append("\t".join(str(c) if c is not None else "" for c in row))
    return "\n".join(lines)


def extract_image(content: bytes, content_type: str) -> str:
    import base64
    b64 = base64.b64encode(content).decode()
    response = claude.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": content_type, "data": b64}},
                {"type": "text", "text": "Extract all text, numbers, and financial data from this image. Format as structured text."}
            ]
        }]
    )
    return response.content[0].text


def summarize(text: str, filename: str) -> str:
    response = claude.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system="You are a financial analyst. Summarize this document concisely, highlighting key financial figures, trends, and notable items.",
        messages=[{"role": "user", "content": f"Document: {filename}\n\n{text[:50000]}"}]
    )
    return response.content[0].text


def store_document(filename, text, summary):
    result = supabase.table("documents").insert({
        "filename": filename,
        "extracted_text": text,
        "summary": summary,
    }).execute()
    return result.data[0]["id"]


# --- Question Answering ---

class AskRequest(BaseModel):
    question: str

@app.post("/ask")
async def ask_question(req: AskRequest):
    # Load all document summaries (the "memory")
    docs = supabase.table("documents").select("filename, summary, extracted_text").execute()

    memory_context = "\n\n".join(
        f"[{d['filename']}]\nSummary: {d['summary']}"
        for d in docs.data
    )

    # For detail questions, include relevant extracted text
    full_context = memory_context
    if len(docs.data) <= 5:
        # If few docs, include full text
        full_context += "\n\n--- Full Document Text ---\n\n"
        full_context += "\n\n".join(
            f"[{d['filename']}]\n{d['extracted_text'][:10000]}"
            for d in docs.data
        )

    response = claude.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=f"""You are a financial analyst with perfect memory of all documents uploaded by the user.
You have access to the following documents:

{full_context}

Answer questions by referencing specific documents and numbers. If you need to compare across documents, do so. Always cite which document your answer comes from.""",
        messages=[{"role": "user", "content": req.question}]
    )
    return {"answer": response.content[0].text}


# --- Audio Summary ---

@app.post("/summarize/{doc_id}")
async def generate_audio_summary(doc_id: int):
    doc = supabase.table("documents").select("*").eq("id", doc_id).execute()
    if not doc.data:
        return {"error": "Document not found"}

    summary_text = doc.data[0]["summary"]

    # Call MiniMax TTS
    audio_url = generate_tts(summary_text)

    # Store audio reference
    supabase.table("audio_summaries").insert({
        "document_id": doc_id,
        "audio_url": audio_url,
    }).execute()

    return {"audio_url": audio_url, "summary": summary_text}


def generate_tts(text: str) -> str:
    response = requests.post(
        "https://api.minimax.io/v1/t2a_v2",
        headers={
            "Authorization": f"Bearer {MINIMAX_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "speech-02-hd",
            "text": text[:10000],
            "voice_setting": {
                "voice_id": "English_Male_1",
                "speed": 1.0,
                "vol": 1.0,
                "pitch": 0
            },
            "audio_setting": {
                "sample_rate": 24000,
                "bitrate": 128000,
                "format": "mp3"
            }
        }
    )
    audio_data = response.json()
    # Store audio bytes in Supabase Storage
    # (exact response format depends on MiniMax API version)
    audio_bytes = audio_data.get("audio_file") or audio_data.get("data", {}).get("audio")
    if audio_bytes:
        import base64
        decoded = base64.b64decode(audio_bytes)
        path = f"audio/{doc_id}_{int(time.time())}.mp3"
        supabase.storage.from_("audio").upload(path, decoded)
        return supabase.storage.from_("audio").get_public_url(path)
    return None
```

### n8n Email Intake Workflow (Node Configuration)

```json
{
  "nodes": [
    {
      "name": "Email Trigger",
      "type": "n8n-nodes-base.emailReadImap",
      "parameters": {
        "mailbox": "INBOX",
        "options": {
          "allowUnauthorizedCerts": false
        }
      }
    },
    {
      "name": "Extract Attachment",
      "type": "n8n-nodes-base.moveBinaryData",
      "parameters": {
        "mode": "binaryToJson"
      }
    },
    {
      "name": "POST to Backend",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "method": "POST",
        "url": "https://your-backend.railway.app/upload",
        "sendBody": true,
        "contentType": "multipart-form-data",
        "bodyParameters": {
          "parameters": [
            {
              "name": "file",
              "parameterType": "formBinaryData",
              "inputDataFieldName": "attachment_0"
            }
          ]
        }
      }
    }
  ]
}
```

### Supabase Schema (Run in Supabase SQL Editor)

```sql
-- Documents table
create table documents (
  id bigserial primary key,
  filename text not null,
  extracted_text text,
  summary text,
  file_type text,
  created_at timestamptz default now()
);

-- Memory context (structured key facts)
create table memory_context (
  id bigserial primary key,
  document_id bigint references documents(id),
  key_facts jsonb default '[]',
  entities jsonb default '[]',
  numbers jsonb default '[]',
  created_at timestamptz default now()
);

-- Audio summaries
create table audio_summaries (
  id bigserial primary key,
  document_id bigint references documents(id),
  audio_url text,
  voice_id text default 'English_Male_1',
  created_at timestamptz default now()
);

-- Enable realtime for documents (so Lovable UI auto-updates)
alter publication supabase_realtime add table documents;

-- Create storage buckets
insert into storage.buckets (id, name, public)
values ('documents', 'documents', true),
       ('audio', 'audio', true);
```

---

## 8. Risk Mitigation

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| **Lovable generates broken code** | High | Medium | Keep UI simple. Have a backup plan to write raw React if Lovable fails on a critical component |
| **MiniMax API is slow or down** | Medium | Low | TTS is a nice-to-have. Pre-generate one audio clip as a backup demo asset |
| **Claude API rate limits** | Low | High | Use Sonnet (not Opus) for speed. Cache document summaries so you don't re-summarize |
| **CORS issues between Lovable and backend** | High | Medium | Use n8n webhook as a proxy, or configure FastAPI CORS to allow all origins |
| **Document parsing fails on real PDFs** | Medium | High | Test with your demo documents early (hour 2). Have 2-3 clean PDFs ready |
| **n8n email trigger doesn't work** | Medium | Low | This is a demo enhancement, not core. Skip if it's not working by hour 5 |
| **Supabase free tier limits** | Low | Low | 500MB database, 1GB storage, 50MB file uploads. More than enough for a hackathon |
| **Running out of Lovable credits** | Medium | High | Draft all prompts in a text file first. Be specific and complete in each prompt. Avoid "try this, try that" loops |

### Pre-Hackathon Checklist

- [ ] Supabase project created, API keys saved
- [ ] Anthropic API key with sufficient credits
- [ ] MiniMax API key from platform.minimax.io
- [ ] n8n Cloud account created
- [ ] Lovable account with sufficient credits
- [ ] Railway/Render account for backend deployment
- [ ] 3-4 sample financial documents (income statement PDF, balance sheet Excel, receipt image)
- [ ] This guide read and internalized

### Demo Script (2-3 Minutes)

1. **"Here's Document Memory - an AI that never forgets your financial documents."** (show clean UI)
2. **Upload a PDF income statement.** Wait for it to process. Show the summary appear in the sidebar.
3. **Upload an Excel balance sheet.** Show it added to memory.
4. **Ask: "What was the revenue in Q3?"** - AI answers, citing the PDF.
5. **Ask: "What's the debt-to-equity ratio?"** - AI cross-references both documents.
6. **Click "Narrate"** - MiniMax reads the summary aloud.
7. **"And it works from email too."** Show n8n workflow, send an email with an attachment, watch it appear in the UI.
8. **"Every document makes the agent smarter. It's cumulative financial memory."**

---

## Sources

### Lovable
- [Lovable - AI App Builder](https://lovable.dev/)
- [Lovable Review 2026 - Best AI App Builder?](https://www.nocode.mba/articles/lovable-ai-app-builder)
- [Lovable Review 2026 - Pros and Cons](https://www.eesel.ai/blog/lovable)
- [Lovable Supabase Integration](https://docs.lovable.dev/integrations/supabase)
- [SheBuilds Lovable Hackathon - Lessons Learned](https://medium.com/@sashamalinovska/shebuilds-lovable-hackathon-the-good-the-ai-lies-and-the-design-system-i-shouldve-made-a6f169e05e3d)
- [Non-Technical Hackathon Stack with Lovable](https://momen.app/blogs/lovable-momen-for-non-technical-hackathon/)
- [Lovable Review - $6.6B AI App Builder 2.0 Tested](https://aitoolanalysis.com/lovable-review/)
- [Built a Full Web App with n8n, Lovable & Supabase](https://lovable.dev/video/i-built-a-full-web-app-with-n8n-lovable-supabase-no-code)

### n8n
- [n8n Docs](https://docs.n8n.io/)
- [n8n Webhook Integrations](https://n8n.io/integrations/webhook/)
- [n8n RAG Workflows (610+)](https://n8n.io/workflows/categories/ai-rag/)
- [n8n RAG Documentation](https://docs.n8n.io/advanced-ai/rag-in-n8n/)
- [n8n Webhook Tutorial 2026](https://lumberjack.so/n8n-webhook-tutorial-trigger-workflows-from-anywhere/)
- [n8n Guide 2026 - Features Deep Dive](https://hatchworks.com/blog/ai-agents/n8n-guide/)
- [Awesome n8n Templates (280+)](https://github.com/enescingoz/awesome-n8n-templates)

### MiniMax
- [MiniMax API Docs - Models](https://platform.minimax.io/docs/guides/models-intro)
- [MiniMax API Overview](https://platform.minimax.io/docs/api-reference/api-overview)
- [MiniMax MCP Server (GitHub)](https://github.com/MiniMax-AI/MiniMax-MCP)
- [MiniMax Speech-02 HD on fal.ai](https://fal.ai/models/fal-ai/minimax/speech-02-hd)
- [MiniMax 2.5 Review and Setup Guide](https://advenboost.com/minimax-2-5-review-setup-guide/)
- [MiniMax API Keys - Coding Plan vs General](https://supergok.com/minimax-api-keys-explained-coding-plan-vs-general-api/)
- [2026 Guide to MiniMax AI](https://techiblog.space/blog/MiniMax-AI.html)

### Architecture & Hackathon Patterns
- [Claude AI Agents Architecture Guide 2026](https://dextralabs.com/blog/claude-ai-agents-architecture-deployment-guide/)
- [How to Build an AI Agent with Claude API](https://dev.to/dextralabs/how-to-build-an-ai-agent-from-scratch-using-claude-api-with-full-code-4b40)
- [Building a Multi-Agent Hackathon Project in 72 Hours](https://lablab.ai/blog/my-experience-building-a-multi-agent-hackathon-project-within-72-hours)
