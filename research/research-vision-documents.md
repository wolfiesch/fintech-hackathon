# Vision-Based Financial Document Understanding: State of the Art (Early 2026)

Research report covering vision language models, OCR-free analysis, multi-modal retrieval, and practical approaches for financial document AI.

---

## Table of Contents

1. [Vision Language Models for Financial Documents](#1-vision-language-models-for-financial-documents)
2. [ColPali / ColQwen2: Late-Interaction Vision Retrieval](#2-colpali--colqwen2-late-interaction-vision-retrieval)
3. [OCR-Free Document Analysis](#3-ocr-free-document-analysis)
4. [Multi-Modal RAG](#4-multi-modal-rag)
5. [Financial Document Benchmarks](#5-financial-document-benchmarks)
6. [Practical Comparison for Hackathons](#6-practical-comparison-for-hackathons)
7. [Sources](#sources)

---

## 1. Vision Language Models for Financial Documents

### The Big Three: GPT-4o / Claude / Gemini

All major frontier VLMs now accept images natively - you can screenshot a balance sheet page and ask questions about it. But their strengths and failure modes differ meaningfully for financial content.

#### GPT-4o (and GPT-4.1)

**Strengths:**
- Strongest mathematical reasoning among VLMs, which matters for verifying totals, cross-footing, and catching arithmetic errors in financial statements.
- Solid chart and graph interpretation - continuous improvement across model iterations.
- Well-supported API with structured output modes (JSON schema enforcement) that help constrain extraction to expected formats.

**Weaknesses:**
- Invents text and numbers that aren't in the image, especially with small or low-contrast text. When reading a screenshot for a specific data point (e.g., a stock price at a time point), GPT-4o sometimes grabs an unrelated number from the image rather than deducing the correct value through spatial reasoning.
- On the RD-TableBench benchmark (1,000 PhD-annotated tables), GPT-4o scored 76.0% - behind Claude Sonnet 3.5 (80.7%), Azure Document Intelligence (82.7%), and specialized tools like DocLD (92.4%).
- Requires a "grounding" strategy: asking the model to cite evidence from the image ("quote the exact cell") reduces hallucination but doesn't eliminate it.

**Cost (as of early 2026):** ~$2.50/1M input tokens (images count at ~765 tokens per 512x512 tile). A 20-page financial statement at high-res screenshots runs roughly $0.15-0.30 per document.

#### Claude (3.7 Sonnet / Opus 4)

**Strengths:**
- Best factual accuracy among the frontier models in financial NLP evaluations (August-October 2025 study across 10-K filings).
- Native PDF support: Claude's API accepts PDF files directly (up to 100 pages), using a combination of text extraction and vision on each page. No need to screenshot manually.
- Scored 80.7% on RD-TableBench, outperforming GPT-4o (76.0%) on standardized table extraction.
- Particularly strong on complex financial charts with detailed data series - "stood out with flying colors" in comparative tests on financial chart extraction.

**Weaknesses:**
- Clarity and completeness scores are somewhat lower than GPT in some evaluations - Claude occasionally omits context that GPT includes.
- 100-page PDF limit means multi-hundred-page annual reports need chunking.
- Can struggle with very wide tables (167+ columns) that get compressed at standard image resolutions.

**Cost:** ~$3.00/1M input tokens for Sonnet. PDF pages count as ~1,500 tokens each (text-extracted pages) or more if image-heavy.

#### Gemini (2.5 Pro / 2.0 Flash)

**Strengths:**
- The context window advantage is decisive: 1M tokens (2M for 2.5 Pro) means you can feed an entire 1,000-page document set in a single API call. No chunking, no retrieval pipeline needed for moderate-sized corpora.
- Processes PDFs natively through the API, handling images, tables, and charts without text extraction preprocessing.
- Highest ROUGE-1 scores (0.56) in financial NLP evaluations, indicating the most comprehensive lexical coverage of source material.
- Gemini 2.0 Flash is extremely cost-effective for high-volume processing.

**Weaknesses:**
- The massive context window trades off against precision - when feeding hundreds of pages, the model can lose track of specific cell values in dense tables.
- Weaker on qualitative financial reasoning compared to GPT and Claude in head-to-head evaluations.
- Response length varies more; sometimes overly verbose, sometimes truncated.

**Cost:** Gemini 2.0 Flash is the cheapest option at ~$0.075/1M input tokens. Gemini 2.5 Pro at ~$1.25/1M. For a hackathon, Flash is almost free.

### What Works Well Across All VLMs

- **Simple financial statements** (clean P&L, balance sheet with <30 rows): All models extract data reliably at 90%+ accuracy.
- **Chart interpretation**: Reading trends, comparing bars, identifying outliers - all strong.
- **Narrative sections**: MD&A, footnotes, risk factors - excellent comprehension.
- **Cross-referencing**: "Does the cash flow statement's ending cash match the balance sheet?" - all models can do this when both are in context.

### What Breaks Across All VLMs

- **Dense multi-sheet workbooks**: A 71-tab Excel CDS databook with 167-column wide tables will overwhelm any VLM. You can't screenshot this meaningfully.
- **Merged cells and complex table structures**: Nested headers, multi-level row groupings, and merged cells cause all models to misparse row-column alignment.
- **Small text at low resolution**: If you screenshot an entire page and the font renders at <8px, expect hallucinated digits. Financial documents are digit-dense - one wrong number cascades.
- **Currency and unit disambiguation**: "$1,234" vs "1,234 units" vs "1.234" (European decimal notation) - all models occasionally get confused without explicit prompting.
- **Multi-page tables that span page breaks**: A table that starts on page 4 and continues on page 5 - models frequently fail to stitch these together.

---

## 2. ColPali / ColQwen2: Late-Interaction Vision Retrieval

### How It Works

ColPali extends the ColBERT late-interaction retrieval architecture to vision. Instead of encoding documents as text, it encodes each page as an image using a Vision Language Model (PaliGemma-3B for ColPali, Qwen2-VL-2B for ColQwen2), producing a set of multi-vector embeddings per page.

**The pipeline:**
1. **Indexing**: Each document page is rendered as an image. The VLM's vision encoder (ViT) produces patch-level embeddings (e.g., 1024 patches per page). These are projected to a shared embedding space via a linear layer. You store all patch vectors per page.
2. **Querying**: A text query is tokenized and encoded through the same model's language tower, producing token-level query vectors.
3. **Scoring (Late Interaction)**: Each query token vector computes max-similarity against all page patch vectors (MaxSim). The final relevance score sums these per-token max similarities. This is the "late interaction" - fine-grained token-to-patch matching that captures spatial layout, not just semantic similarity.

**Why this matters for financial documents:** A query like "what was Q3 revenue?" matches not just the word "revenue" but the visual position of Q3 column headers, the layout of the table, and even chart elements - all without OCR.

### Performance

- ColPali achieved 81.3 nDCG@5 on the original ViDoRe benchmark, outperforming all OCR-based retrieval baselines.
- ColQwen2 improved this by +5.3 nDCG@5 over ColPali, benefiting from dynamic resolution support (pages aren't squished into fixed squares).
- Late interaction is critical: dropping to single-vector embeddings (BiPali/BiQwen2) causes a 25-27 point nDCG@5 collapse. The fine-grained matching is what makes it work.
- NVIDIA's Nemotron ColEmbed V2 8B now leads the ViDoRe V3 leaderboard at 63.42 NDCG@10 (V3 is a harder, more diverse benchmark).
- Current SOTA on the original ViDoRe exceeds 90 nDCG@5 as of early 2026.

### Practical Infrastructure for a Hackathon

**Model sizes:**
| Model | Parameters | Base VLM | VRAM for Indexing | Query Latency |
|-------|-----------|----------|-------------------|---------------|
| ColPali | 3B | PaliGemma-3B | ~10.5 GB | ~30ms/query |
| ColQwen2 | 2B | Qwen2-VL-2B | ~8 GB | ~25ms/query |
| ColSmol | <1B | SmolVLM | ~4 GB | ~15ms/query |
| ColFlor | 174M | Florence-based | ~2 GB | ~10ms/query |

**What you need:**
- A single GPU with 12+ GB VRAM (an A10G on Lambda/RunPod, or even a local RTX 3060 12GB) is sufficient for ColQwen2 inference.
- Index storage: each page produces ~1024 float32 vectors of dimension 128 = ~512KB per page. A 1,000-page corpus takes ~500MB of vector storage.
- Vector DB: Qdrant, Milvus, or Vespa all support multi-vector/late-interaction scoring. Weaviate added ColBERT-style scoring. For a hackathon, even an in-memory numpy index works.

**Hackathon verdict:** ColPali/ColQwen2 is practical IF you have GPU access. A Colab Pro notebook with a T4/A100 works fine. The real question is whether you need retrieval at all - if your corpus is <50 pages, just feed everything into Gemini's 1M context window and skip the retrieval step entirely.

### When to Use ColPali vs. Just Calling a VLM API

| Scenario | ColPali | VLM API directly |
|----------|---------|-----------------|
| Large corpus (100+ pages), need to find relevant pages | Yes - this is the sweet spot | Too expensive/slow to process everything |
| Small corpus (<50 pages) | Overkill | Feed it all into Gemini Flash |
| Need to understand table contents, not just find pages | No - ColPali retrieves, doesn't extract | Yes - VLM reads and reasons |
| Latency-sensitive (sub-second) | Yes - ~30ms retrieval | No - VLM inference takes 2-10s |
| No GPU available | No | Yes - API-only |

**The practical pattern:** Use ColPali/ColQwen2 as a retrieval layer, then pass retrieved pages to a VLM API for extraction and reasoning. This is a two-stage architecture: visual retrieval then visual understanding.

---

## 3. OCR-Free Document Analysis

### The Paradigm Shift

The traditional pipeline for financial document AI has been: PDF -> OCR (Tesseract/Textract/Document AI) -> text chunks -> LLM. As of early 2026, the industry is moving toward end-to-end VLMs that process document images directly, skipping OCR entirely.

### Current OCR-Free Approaches

#### 1. Direct VLM APIs (GPT-4o, Claude, Gemini)

Feed page images or PDFs directly to frontier models. No OCR, no preprocessing. The model "sees" the page and extracts information from its visual understanding.

**Accuracy on financial documents:** 76-81% on standardized table benchmarks (RD-TableBench). Good enough for draft extraction, not good enough for production without human review.

#### 2. Specialized Document VLMs

**Mistral OCR 3** (December 2025): Currently the strongest dedicated document parsing model. Converts complex layouts to LLM-ready Markdown/HTML in a single pass. Key numbers:
- 96.6% accuracy on tables (vs. Textract's 84.8%)
- 88.9% on handwriting (vs. Azure's 78.2%)
- Superior merged cell and header detection - critical for financial statements
- Available as an API, competitively priced

**PaddleOCR-VL-1.5** (January 2026, Baidu): Open-source, achieved 94.5% on OmniDocBench v1.5. Supports 100+ languages. A strong choice if you need self-hosted OCR-free parsing.

**dots.ocr** (July 2025): Built on fine-tuned Qwen2.5-VL 3B. Open-source. Good accuracy but less battle-tested on financial content specifically.

#### 3. Hybrid Approaches

Recent research (Multi-Stage Field Extraction, late 2025) combines lightweight VLMs with classical preprocessing and page retrieval. The pattern: use a fast model to identify page regions, then a more capable VLM to extract structured data from those regions. This works well for long, scanned, noisy, and multilingual financial reports.

### Financial-Specific Accuracy Reality Check

The honest picture for OCR-free approaches on financial documents:

| Content Type | OCR-Free Accuracy | Notes |
|-------------|-------------------|-------|
| Clean typed text (narrative sections) | 98%+ | Essentially solved |
| Standard tables (<20 cols) | 92-97% | Mistral OCR 3 leads here |
| Complex tables (merged cells, multi-level headers) | 80-90% | Still the hardest problem |
| Handwritten annotations | 85-90% | Improving rapidly |
| Scanned documents (300 DPI+) | 90-95% | Resolution-dependent |
| Low-quality scans (<200 DPI) | 70-85% | Major accuracy cliff |
| Wide tables (50+ columns) | 60-80% | Column alignment breaks down |

### Key Insight: OCR-Free Does Not Mean Preprocessing-Free

Even with VLMs, you still benefit from:
- **Resolution optimization**: Feeding a 4K render of each page rather than a low-res screenshot dramatically improves digit accuracy.
- **Page segmentation**: Identifying table regions vs. text regions and processing them separately.
- **Post-processing validation**: Cross-footing row/column totals, checking that extracted numbers sum correctly, verifying currency symbols.

A study from May 2025 found that while vision-based RAG performs well on documents it has been fine-tuned on, OCR-based RAG generalizes better to unseen documents of varying quality. For a hackathon demo, OCR-free is simpler and impressive. For production on diverse real-world financial documents, a hybrid approach wins.

---

## 4. Multi-Modal RAG

### The Challenge

Financial document corpora are inherently multi-modal: PDF annual reports contain text, tables, charts, and images. Excel workbooks have structured tabular data. Slide decks have mixed visual/text content. A useful RAG system needs to index and retrieve across all of these.

### Three Architecture Patterns

#### Pattern A: Unified Embedding Space

Map all content types (text, images, tables) into a single vector space using multimodal encoders like CLIP, BLIP-2, or ImageBind. Text queries can retrieve images, and vice versa.

**Pros:** Simple architecture. One index. One similarity metric.
**Cons:** CLIP-family models weren't trained on financial documents. Table content gets poor embeddings because CLIP treats tables as generic images, losing the structural/numerical information.

**Best for:** Corpora where the visual content (charts, diagrams) is as important as the tabular data.

#### Pattern B: Modality-Specific Indexes with Cross-Modal Re-ranking

Maintain separate indexes: one for text chunks (standard text embeddings), one for page images (vision embeddings), one for table structures (specialized table embeddings). A query hits all indexes, and a re-ranker fuses results.

**Pros:** Each modality uses its best encoder. Tables get proper structural encoding.
**Cons:** Complex architecture. Score fusion across modalities requires tuning. More infrastructure.

**Best for:** Production systems where accuracy on each modality matters.

**Implementation sketch:**
```
Query -> [Text Encoder] -> Text Index -> Top-K text chunks
      -> [Vision Encoder] -> Image Index -> Top-K page images
      -> Re-ranker (cross-encoder or LLM-based) -> Final ranked results
      -> VLM for generation
```

#### Pattern C: ColPali-Style Visual Retrieval + VLM Generation

Treat everything as page images. Render PDFs as images, screenshot Excel sheets, capture slides. Use ColPali/ColQwen2 for retrieval, then pass retrieved pages to a VLM for understanding.

**Pros:** Radically simple indexing - everything is an image. No OCR, no text extraction, no table parsing at index time. Layout and visual context are preserved.
**Cons:** Loses Excel structure/formulas. Can't search within cell values. Retrieval quality depends on visual similarity, not semantic content.

**Best for:** Hackathons and prototypes. The simplicity is the feature.

### Practical Indexing Strategies for Mixed Corpora

| Document Type | Recommended Indexing | Why |
|--------------|---------------------|-----|
| PDF (text-heavy) | Extract text with pdfplumber + embed chunks | Text search is more precise for narrative content |
| PDF (table-heavy) | Render pages as images + ColPali embeddings | Visual retrieval preserves table layout |
| PDF (mixed) | Both: text chunks AND page images | Query routes to best modality |
| Excel/CSV | Extract as text (cell values) + render sheets as screenshots | Need both searchable values and visual layout |
| Slide decks | Render as images + extract speaker notes as text | Visual content dominates |

### Tools for Building Multi-Modal RAG (Early 2026)

- **LlamaIndex**: `MultiModalVectorStoreIndex` supports separate text and image collections with joint retrieval. Integrates with CLIP, OpenCLIP, and VLMs for generation.
- **LangChain**: Multi-vector retriever patterns, though less mature on the multi-modal side.
- **Unstructured.io**: Partitions PDFs into text, tables, and images automatically. Good preprocessing for Pattern B.
- **Docling** (IBM): Open-source document parser that outputs structured representations. Integrates with standard RAG pipelines.
- **Morphik**: Specialized multi-modal RAG platform with native support for mixed document corpora.

---

## 5. Financial Document Benchmarks

### FinMMDocR (AAAI 2026)

The most relevant benchmark for financial document AI as of early 2026.

**What it tests:** Real-world financial multimodal reasoning requiring scenario awareness, document understanding, and multi-step computation.

**Dataset:** 1,200 expert-annotated problems across 837 Chinese/English documents (9 types), averaging 50.8 pages with rich visual elements. Problems demand an average of 11 reasoning steps (5.3 extraction + 5.7 calculation steps). 65% require cross-page evidence.

**Key results:**
- **Best MLLM accuracy: 58.0%** - even frontier models struggle with multi-step financial reasoning.
- Visual embedding retrieval (ColQwen2.5) consistently outperformed text-only RAG approaches.
- Different RAG methods showed significant performance variations, suggesting retrieval strategy matters as much as the generation model.

**What this tells us:** Current VLMs are far from reliable on complex financial analysis that requires synthesizing information across pages and performing multi-step calculations. They're useful as assistants but can't replace domain expertise.

### FinTabNet

**What it tests:** Table detection and structure recognition on financial documents.

**Dataset:** 112K+ tables from S&P 500 company annual reports (SEC filings).

**Key results (early 2026):**
| System | Accuracy |
|--------|----------|
| DocLD | ~82.1% |
| GTE (IBM) | ~78% |
| TATR (Microsoft) | ~65% |

**What this tells us:** Table extraction on real financial documents remains a hard problem. Even the best systems miss ~18% of table structures. Merged cells, multi-level headers, and spanning rows are the primary failure modes.

### ViDoRe (Visual Document Retrieval Benchmark)

**What it tests:** Can a model retrieve the right document page given a text query, based on visual content?

**Versions:**
- **ViDoRe V1** (2024): Original benchmark. ColPali scored 81.3 nDCG@5. Current SOTA exceeds 90.
- **ViDoRe V2** (2025): Harder, more diverse tasks.
- **ViDoRe V3** (2026): 26,000+ pages, 3,000+ queries, 6 languages, 10 datasets. Enterprise-focused. Top score: Nemotron ColEmbed V2 8B at 63.42 NDCG@10.

**What this tells us:** Visual retrieval has improved dramatically in 18 months. ColPali was groundbreaking; the field has already moved well past it. But V3's harder benchmark shows there's still meaningful room to improve on enterprise document collections.

### OmniDocBench (CVPR 2025)

**What it tests:** Comprehensive document parsing across diverse layouts.

**Key results:** PaddleOCR-VL-1.5 achieved 94.5%, surpassing commercial solutions. Mistral OCR 3 and Docling are also evaluated on this benchmark.

### RD-TableBench

**What it tests:** 1,000 PhD-annotated diverse tables (not financial-specific).

**Key results:**
| System | Accuracy |
|--------|----------|
| DocLD | 92.4% |
| Reducto | 90.2% |
| Azure Document Intelligence | 82.7% |
| Claude Sonnet 3.5 | 80.7% |
| AWS Textract | 80.9% |
| GPT-4o | 76.0% |

### The Takeaway from Benchmarks

1. Frontier VLMs (GPT-4o, Claude, Gemini) score 76-81% on table extraction. Not bad, but not production-grade without validation.
2. Specialized document models (Mistral OCR 3, DocLD, PaddleOCR-VL) beat general-purpose VLMs by 10-15 points on structured extraction.
3. Multi-step financial reasoning (FinMMDocR) remains genuinely hard - 58% best accuracy suggests we're in "useful copilot" territory, not "autonomous agent" territory.
4. Visual retrieval (ViDoRe) is largely solved for simple queries on clean documents, but enterprise-scale multi-lingual corpora still challenge the best models.

---

## 6. Practical Comparison for Hackathons

You're at a hackathon. You need to upload financial documents and have an AI understand them. Here are your three options, compared honestly.

### Option A: Text Extraction -> LLM

**Stack:** pypdfium2 or pdfplumber for PDF text/table extraction -> chunk text -> send to GPT-4o/Claude/Gemini API.

**Implementation time:** 2-4 hours.

```python
# Minimal viable pipeline
import pdfplumber

def extract_and_query(pdf_path, question):
    with pdfplumber.open(pdf_path) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text() or ""
            for table in page.extract_tables():
                text += "\n" + format_table(table) + "\n"

    # Send to LLM
    response = llm.chat(
        messages=[
            {"role": "system", "content": "You are a financial analyst."},
            {"role": "user", "content": f"Document:\n{text}\n\nQuestion: {question}"}
        ]
    )
    return response
```

**Pros:**
- Fastest to implement. No GPU needed. Cheapest API costs.
- pdfplumber's table extraction is surprisingly good on clean financial PDFs.
- Text is searchable, debuggable, inspectable - you can see exactly what the LLM received.
- Works great for text-heavy documents (MD&A, footnotes, narrative disclosures).

**Cons:**
- Tables with merged cells, multi-level headers, or complex formatting get mangled during text extraction. This is the #1 failure mode for financial documents.
- Charts and graphs are completely lost - pdfplumber extracts zero information from them.
- Scanned PDFs return empty text. Need to add an OCR step (Tesseract, etc.) for scans.
- Wide tables (common in financial databooks) lose column alignment in plain text.
- pypdfium2 is fast (0.003s) but gives you raw text with no structure. pdfplumber (0.10s) gives tables but is 30x slower.

**When to use:** Your documents are clean, digitally-generated PDFs (not scans). The content is primarily text and simple tables. You need something working in under 2 hours.

### Option B: Screenshot Pages -> Vision API

**Stack:** pypdfium2 or pdf2image to render pages as PNGs -> send to GPT-4o/Claude/Gemini vision API.

**Implementation time:** 1-3 hours.

```python
# Minimal viable pipeline
import pypdfium2 as pdfium

def screenshot_and_query(pdf_path, question):
    pdf = pdfium.PdfDocument(pdf_path)
    images = []
    for page in pdf:
        bitmap = page.render(scale=2)  # 2x for better digit clarity
        images.append(bitmap.to_pil())

    # Send pages as images to VLM
    response = vlm.chat(
        messages=[{
            "role": "user",
            "content": [
                *[{"type": "image", "image": img} for img in images],
                {"type": "text", "text": f"Question: {question}"}
            ]
        }]
    )
    return response
```

**Pros:**
- Preserves ALL visual information: tables, charts, formatting, merged cells, colors, logos.
- Works on scanned documents with zero extra effort.
- Dead simple - no parsing logic, no table extraction code, no error handling for malformed PDFs.
- Claude's native PDF support makes this even simpler (just upload the PDF directly).
- Gemini Flash can process 1,000+ pages in a single call at negligible cost.

**Cons:**
- More expensive per page: each high-res page image costs ~765 tokens (GPT-4o) to ~1,500 tokens (Claude). A 50-page document is $0.15-0.75 depending on the model.
- VLMs hallucinate specific digits. "Revenue: $12,847,231" might come back as "$12,847,321". The model is reading pixels, not text - small digits at standard resolution are ambiguous.
- Slower: each page takes 1-3 seconds for the VLM to process. A 50-page document takes 1-2 minutes.
- Resolution matters enormously: render at 2x or 3x scale for financial documents. Default 1x will lose critical detail on dense tables.
- No structured intermediate representation - you can't debug what the model "saw" vs. what it hallucinated.

**When to use:** Your documents have charts, complex tables, or visual elements that text extraction misses. You're OK with slightly higher cost and latency. Your demo needs to handle scanned documents or messy layouts.

### Option C: ColPali-Style Visual Embedding

**Stack:** ColQwen2 (or ColPali) to embed pages -> vector store -> retrieve relevant pages -> VLM API for extraction.

**Implementation time:** 4-8 hours (including GPU setup).

**Pros:**
- Scales to large corpora: embed once, retrieve in milliseconds.
- The retrieval step itself is impressive for demos ("watch it find the right page instantly from 500 documents").
- Preserves visual context through the entire pipeline.
- 30ms query latency after indexing.

**Cons:**
- Requires a GPU (10.5 GB VRAM for ColPali). Need Colab Pro, RunPod, or similar.
- ColPali retrieves pages, it doesn't extract data. You still need Option A or B for the extraction step after retrieval. This is a retrieval system, not an understanding system.
- Index storage: ~500KB per page, ~500MB for 1,000 pages. Non-trivial for large corpora.
- More complex architecture to explain in a hackathon demo. Judges may not appreciate the retrieval sophistication if the extraction step is the same as everyone else's.
- For <50 pages, this is strictly worse than just feeding everything to Gemini Flash.

**When to use:** Your demo specifically involves searching across a large corpus of documents (100+ pages). You want to show off a retrieval-first architecture. You have GPU access and time to set up the infrastructure.

### Decision Matrix

| Factor | A: Text Extract | B: Vision API | C: ColPali + VLM |
|--------|-----------------|---------------|-------------------|
| **Setup time** | 2-4 hrs | 1-3 hrs | 4-8 hrs |
| **GPU required** | No | No | Yes (12+ GB) |
| **Cost per document** | $0.01-0.05 | $0.15-0.75 | $0.01 index + $0.15-0.75 extract |
| **Handles charts** | No | Yes | Retrieval only, need B for extraction |
| **Handles scans** | No (needs OCR) | Yes | Yes for retrieval |
| **Table accuracy** | High on clean PDFs, poor on complex | Medium (hallucination risk) | N/A (retrieval only) |
| **Scales to 1000+ pages** | Needs chunking + RAG | Expensive; or use Gemini 1M ctx | Yes, this is the sweet spot |
| **Wow factor for judges** | Low | Medium | High (if explained well) |
| **Production readiness** | Highest | Medium | Medium-High |

### The Recommended Hackathon Stack

**For most hackathon scenarios (upload a few financial documents, ask questions):**

1. **Use Claude's native PDF support or Gemini Flash** as your primary path. Upload the PDF directly. Ask questions. Done. This is Option B but even simpler - you don't render screenshots, you just send the PDF.

2. **Add pdfplumber as a fallback** for cases where you need precise table data. Extract tables, format as Markdown, include in the prompt alongside the visual content.

3. **Only add ColPali if** your demo specifically involves searching across a large document corpus. If you do, use ColQwen2 (smaller, better accuracy than original ColPali) and pair it with Gemini Flash for extraction.

**The 80/20 answer:** Claude or Gemini Flash with direct PDF upload gets you 80% of the value in 20% of the time. Start there. Add complexity only if your demo demands it.

### A Note on Mistral OCR 3

If your hackathon use case requires high-fidelity table extraction specifically (e.g., extracting all line items from a financial statement into structured JSON), consider Mistral OCR 3 as your preprocessing step. At 96.6% table accuracy, it's the best available tool for converting complex financial tables to structured Markdown/HTML. Then feed that structured output to any LLM for reasoning. This is a strong middle ground between raw pdfplumber extraction and pure vision approaches.

---

## Sources

### Vision Language Models
- [Evaluating LLMs in Financial NLP (2025)](https://www.arxiv.org/pdf/2507.22936)
- [Claude vs ChatGPT vs Gemini: Enterprise Guide](https://intuitionlabs.ai/articles/claude-vs-chatgpt-vs-copilot-vs-gemini-enterprise-comparison)
- [AI Models and Document Understanding (Glean)](https://www.glean.com/perspectives/which-ai-models-truly-excel-at-document-understanding)
- [Claude 3.5 Sonnet for Financial Chart Extraction](https://medium.com/@basics.machinelearning/how-does-claude-3-5-sonnet-perform-in-extracting-complex-charts-from-financial-reports-db6d3c1a4d68)
- [Claude 3.7 Sonnet PDF Processing](https://shekhargulati.com/2025/03/05/claude-3-7-sonnet-is-good-at-pdf-processing/)
- [Claude PDF Support Docs](https://platform.claude.com/docs/en/build-with-claude/pdf-support)
- [Gemini Document Understanding](https://ai.google.dev/gemini-api/docs/document-processing)
- [Gemini 2.5 Technical Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_v2_5_report.pdf)
- [GPT-4o Vision Guide](https://getstream.io/blog/gpt-4o-vision-guide/)
- [LLMs for Financial Document Analysis](https://intuitionlabs.ai/articles/llm-financial-document-analysis)

### ColPali / ColQwen2
- [ColPali Paper (ICLR 2025)](https://arxiv.org/abs/2407.01449)
- [ColPali GitHub](https://github.com/illuin-tech/colpali)
- [Late Interaction Overview (Weaviate)](https://weaviate.io/blog/late-interaction-overview)
- [ColPali + Milvus Integration](https://zilliz.com/blog/colpali-milvus-redefine-document-retrieval-with-vision-language-models)
- [Nemotron ColEmbed V2](https://arxiv.org/html/2602.03992v1)
- [ColPali Multimodal RAG Tutorial (LearnOpenCV)](https://learnopencv.com/multimodal-rag-with-colpali/)
- [Building a Visual Retrieval Pipeline (MarkTechPost)](https://www.marktechpost.com/2026/02/18/tutorial-building-a-visual-document-retrieval-pipeline-with-colpali-and-late-interaction-scoring/)

### OCR-Free Analysis
- [Mistral OCR 3 Announcement](https://mistral.ai/news/mistral-ocr-3)
- [Mistral OCR 3 Technical Review](https://pyimagesearch.com/2025/12/23/mistral-ocr-3-technical-review-sota-document-parsing-at-commodity-pricing/)
- [Document Data Extraction: LLMs vs OCRs (Vellum)](https://vellum.ai/blog/document-data-extraction-llms-vs-ocrs)
- [Multi-Stage Field Extraction with VLMs](https://arxiv.org/html/2510.23066v1)
- [Vision-Based vs OCR-Based Document Retrieval](https://arxiv.org/html/2505.05666v1)
- [AI OCR Model Comparison](https://intuitionlabs.ai/articles/ai-ocr-models-pdf-structured-text-comparison)
- [Open-Source OCR Models Guide (E2E)](https://www.e2enetworks.com/blog/complete-guide-open-source-ocr-models-2025)

### Multi-Modal RAG
- [Survey of Multimodal RAG (April 2025)](https://arxiv.org/abs/2504.08748)
- [Multi-Modal RAG Guide (LlamaIndex)](https://www.llamaindex.ai/blog/multi-modal-rag-621de7525fea)
- [Multimodal RAG Introduction (NVIDIA)](https://developer.nvidia.com/blog/an-easy-introduction-to-multimodal-retrieval-augmented-generation/)
- [Multimodal RAG with Vision (Microsoft ISE)](https://devblogs.microsoft.com/ise/multimodal-rag-with-vision/)
- [Multimodal Embeddings Guide (Weaviate)](https://weaviate.io/blog/multimodal-guide)
- [RAG Strategies at Scale (Morphik)](https://www.morphik.ai/blog/retrieval-augmented-generation-strategies)

### Financial Document Benchmarks
- [FinMMDocR (AAAI 2026)](https://arxiv.org/abs/2512.24903)
- [FinMMDocR GitHub](https://github.com/BUPT-Reasoning-Lab/FinMMDocR)
- [FinTabNet Benchmarks (Docling)](https://github.com/docling-project/docling-eval/blob/main/docs/FinTabNet_benchmarks.md)
- [DocLD FinTabNet Results](https://docld.com/blog/docld-fintabnet)
- [ViDoRe Benchmark V2](https://huggingface.co/blog/manu/vidore-v2)
- [ViDoRe GitHub](https://github.com/illuin-tech/vidore-benchmark)
- [OmniDocBench (CVPR 2025)](https://github.com/opendatalab/OmniDocBench)

### PDF Extraction Tools
- [7 Python PDF Extractors Compared (2025)](https://dev.to/onlyoneaman/i-tested-7-python-pdf-extractors-so-you-dont-have-to-2025-edition-akm)
- [pypdfium2 Documentation](https://pypdfium2.readthedocs.io/)
- [ParseMyPDF Collection](https://github.com/genieincodebottle/parsemypdf)
