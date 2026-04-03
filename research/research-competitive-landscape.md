# Competitive Landscape: AI + Financial Document Understanding

**Research Date:** April 2026
**Purpose:** Position a hackathon "Document Memory" project against what already exists. Identify genuine novelty vs. reinvention.

---

## Table of Contents

1. [Existing Products](#1-existing-products)
2. [What They Don't Do](#2-what-they-dont-do---gap-analysis)
3. [Academic & Research Projects](#3-academic--research-projects)
4. [Hackathon Prior Art](#4-hackathon-prior-art)
5. [Genuine Novelty Assessment](#5-genuine-novelty-assessment)
6. [Positioning Recommendations](#6-positioning-recommendations)

---

## 1. Existing Products

### Tier 1: Well-Funded, Direct Overlap

#### Basis ($1.15B valuation, $134M raised)

- **What they do:** AI agents that execute end-to-end structured accounting workflows - tax prep, reconciliation, document review. Agents run autonomously for hours across multi-step processes, with humans in the loop at decision points.
- **Key capabilities:** Ingests structured and unstructured data from client documents and ERP platforms. Extracts fields, performs calculations, applies validation rules within compliance frameworks. First AI agent to autonomously complete a 1065 tax return.
- **Target market:** Top 25 accounting firms (30% penetration). Tax/audit agents primarily. Not FDD/advisory yet.
- **Notable:** Built on OpenAI. Long-horizon agent architecture. Claims 30% time savings.

#### DataSnipper ($90M+ estimated ARR, 600K+ users)

- **What they do:** Intelligent automation platform for audit evidence. Excel-native. Core loop: extract data from documents, match it against workpapers, analyze with AI.
- **Key capabilities:** DocuMine (AI document search, TIME Best Inventions 2025), AI Extractions (batch structured extraction from unstructured docs), Excel Agents (autonomous analysis), Disclosure Agents (IFRS/GAAP review). Every AI insight linked to source document.
- **Target market:** Audit firms globally. $1.4B in claimed productivity savings in 2025.
- **Notable:** Excel-centric by design. No structured financial data output format. No QoE/FDD workflows. Strong at single-document intelligence.

#### Fieldguide ($75M Series C, $700M valuation, Goldman Sachs-led)

- **What they do:** AI-native platform for audit and advisory engagement execution. Field Agents operate as part of the engagement team to do high-volume, repeatable work.
- **Key capabilities:** Field Agents automate end-to-end testing workflows (journal entry validation, substantive test procedures, <1% error rate). Agentic Chat understands engagement context. Automates up to 70% of testing. PBC request list management. Financial statement production suite.
- **Target market:** Half of Top 100 US accounting firms. Audit AND advisory.
- **Notable:** Closest to a full engagement platform competitor. Has PBC management. But lacks financial data normalization - it's a workflow/review layer, not a data infrastructure layer. Goldman Sachs is building a portfolio across this space (also backs Canoe).

#### Trullion (Venture-backed, growing)

- **What they do:** AI-powered accounting platform for audit and finance. Context-aware AI that extracts data and executes multi-step audit procedures automatically.
- **Key capabilities:** Automated vouching and tracing. Financial statement review for accuracy and consistency across documents, versions, and prior-year reports. PDF/invoice/contract extraction to Excel. AI chatbot ("Trulli") with source-document linking. Lease accounting (ASC 842/IFRS 16). Revenue recognition (ASC 606/IFRS 15).
- **Target market:** Audit teams and finance departments.
- **Notable:** Claims 95% audit-grade accuracy. Does cross-document consistency checking for financial statements - one of the few that explicitly advertises this. But scope is limited to financial statement audit, not broader document analysis.

#### CaseWare + Extractly (Acquired Jan 2025)

- **What they do:** CaseWare is a legacy audit platform that acquired Extractly, an AI document extraction startup. Extractly is an Excel add-in that extracts and structures data from source documents while maintaining direct links to evidence.
- **Key capabilities:** Validates calculations, compares extracted values against workpapers, identifies inconsistencies across large document volumes. Each data point dynamically linked to source document. Won 2026 FinTech Breakthrough Award.
- **Target market:** Audit firms already on CaseWare platform.
- **Notable:** Bolted-together acquisition, not unified platform. Does identify inconsistencies across documents but within the narrow context of audit workpaper validation.

### Tier 2: Adjacent / Emerging

#### Rogo ($165M raised, $750M valuation)

- **What they do:** AI research platform for finance professionals. Produces institutional-quality outputs: Excel models, investment memos, diligence materials, slide decks.
- **Key capabilities:** Integrates private data rooms, generates tailored question lists, writing assistance, client interaction tracking. Acquired Offset for agentic capabilities. Claims 10 hours/week per analyst saved.
- **Target market:** Investment banks, PE firms, buy-side research.
- **Notable:** Focuses on investment research output, not accounting/audit document analysis. Different buyer persona entirely. But has data room integration and document understanding.

#### Finsider.ai (QoE automation, appears bootstrapped)

- **What they do:** AI-powered QoE report automation. 74-point automated scan that identifies non-recurring items, one-time expenses, and EBITDA adjustments.
- **Key capabilities:** Connects directly to accounting systems (QuickBooks/Xero/NetSuite). 100% transaction coverage vs. sampling. Claims 60% faster QoE, 95% material issue detection.
- **Target market:** M&A advisory, CFOs, CPAs.
- **Notable:** Closest direct QoE competitor. But requires ERP access - no document ingestion from messy files. No request list management. Different entry point (system integration vs. document intake).

#### Inscribe AI (Document fraud detection)

- **What they do:** AI-powered document fraud detection for banks, credit unions, and lenders. Cross-references information across documents within loan applications.
- **Key capabilities:** AI Agents cross-reference across documents, validate against public data, synthesize patterns across applications. Analyzes formatting, structure, metadata, content consistency. Detects AI-generated fraudulent documents.
- **Target market:** Lending/banking (KYC, underwriting).
- **Notable:** Does genuine cross-document analysis and discrepancy detection - but in the lending/KYC context, not financial statement analysis. Reports 1 in 16 documents show fraud signs. Detected 5x increase in AI-generated fraud in 2025.

#### Discrepancy AI (Early stage)

- **What they do:** Converts financial documents into structured data and insights. Automates extraction, analysis, and discrepancy detection.
- **Notable:** Name literally matches the "discrepancy detection" framing. Appears very early stage. Limited public information on actual capabilities.

#### F2.ai ($10M, YC) and Keye ($5M, YC)

- **What they do:** AI copilots for PE buy-side due diligence.
- **F2 capabilities:** Turns unstructured deal materials into structured insights. Specialized Excel reasoning engine that deconstructs formula chains and cross-sheet dependencies. Deterministic financial analysis.
- **Keye capabilities:** "Odin" copilot for PE diligence. Plain English queries, deterministic audit-ready analysis.
- **Target market:** PE/credit firms (buy-side). Different buyer than sell-side advisory.
- **Notable:** F2's Excel formula chain understanding is sophisticated. Neither does cross-document memory accumulation.

#### Docugami (Document AI platform)

- **What they do:** General-purpose document AI. Family of LLMs (2.7B-20B parameters) trained on millions of business documents. Multi-modal (vision + text).
- **Key capabilities:** Knowledge Graphs from documents. Agentic System of Action for business users. MCP server integration. Reduces LLM token usage by 10x via graph-based processing.
- **Target market:** Enterprise document processing (contracts, compliance). Not financial-statement-specific.
- **Notable:** DOES build knowledge graphs from documents. Has vision-based understanding. But horizontal, not financial-specific. No accounting domain knowledge.

### Tier 3: AI-Native ERPs (Different Category, Contextually Relevant)

| Company | Raised | Focus | Relevance |
|---------|--------|-------|-----------|
| **Campfire** | $100M (A+B in 12 weeks) | AI-native ERP for startups. Proprietary Large Accounting Model (LAM). GL, revenue, close management. | Different category (ERP vs. document analysis). But LAM is interesting precedent for domain-specific financial AI models. |
| **Accrual** | $75M | AI-native tax prep/review for CPA firms. Claims 85% prep time reduction. Handles unstructured inputs (emails, handwritten notes, photos). | Processes messy inputs but for tax prep, not general financial analysis. No cross-document memory. |
| **Numeric** | $89M ($51M Series B) | AI accounting close management expanding to full finance platform. 90%+ cash matching. MCP connector for custom agents. | Close management, not document analysis. But has data platform ambitions. |
| **Auditoria.ai** | Series B+ | AI SmartBots for AP/AR, vendor management, accruals. Integrates with Workday, Oracle, SAP, Coupa. | Workflow automation layer on top of ERPs. Does not analyze documents for understanding - routes and automates processes. |

---

## 2. What They Don't Do - Gap Analysis

### Cross-Document Memory Accumulation

**Does any tool accumulate understanding across documents over time, building a richer model with each new document?**

| Product | Cross-Document Memory? | Details |
|---------|----------------------|---------|
| Basis | No | Each agent run is task-specific. No persistent entity graph across engagements. |
| DataSnipper | No | Document-level intelligence only. DocuMine searches within a document set but doesn't build cumulative understanding. |
| Fieldguide | Partial | Engagement context persists within a single engagement. No cross-engagement learning. Agentic Chat "understands engagement context" but scoped to current engagement. |
| Trullion | Partial | Compares current vs. prior-year financial statements. But this is version comparison, not cumulative entity understanding. |
| CaseWare/Extractly | No | Compares extracted values against workpapers but no persistent memory. |
| Rogo | Partial | Can reference data room contents during research. But no persistent entity model that grows over time. |
| Inscribe | Yes (narrow) | Cross-references across documents within an application and across applications. But scoped to fraud signals, not financial entity understanding. |
| Docugami | Yes (narrow) | Builds Knowledge Graphs across document sets. Closest to "document memory." But horizontal - no financial domain semantics. |
| F2.ai | No | Processes deal materials per engagement. No cross-deal memory. |
| Finsider.ai | No | Connects to ERP per engagement. No persistent document memory. |

**Verdict:** No product builds a persistent, growing financial entity model that becomes smarter with each document processed. Inscribe does cross-document analysis for fraud. Docugami builds document knowledge graphs. But neither accumulates financial understanding across an engagement lifecycle.

### Automatic Cross-Document Discrepancy Detection

**Does any tool automatically flag when Document B contradicts Document A?**

| Product | Cross-Doc Discrepancy Detection? | Details |
|---------|--------------------------------|---------|
| Basis | No | Validates within compliance frameworks but doesn't cross-reference source documents. |
| DataSnipper | Partial | Match feature links Excel data to source documents and flags mismatches. But user-initiated, not automatic scanning across all documents. |
| Fieldguide | No | Exception flagging within test procedures, not cross-document contradiction detection. |
| Trullion | Yes (narrow) | Checks consistency across financial statement versions and prior-year reports. Limited to FS-to-FS comparison. |
| CaseWare/Extractly | Yes (narrow) | Identifies inconsistencies across document volumes when comparing to workpapers. Audit-trail-scoped. |
| Inscribe | Yes | Core product. Cross-references across all documents in an application for inconsistencies. But lending/KYC context. |
| Docugami | No | Builds graphs but doesn't proactively flag contradictions. |
| Discrepancy AI | Claimed | Name implies this, but limited public evidence of actual capability. |

**Verdict:** Trullion and CaseWare/Extractly do narrow cross-document consistency checking within audit workflows. Inscribe does genuine cross-document discrepancy detection but for fraud/KYC. Nobody does proactive cross-document discrepancy detection across heterogeneous financial documents (e.g., "the revenue in this tax return doesn't match the P&L you sent last week").

### Vision-Based Document Understanding (No OCR Pipeline)

**Does any tool use multimodal vision models to understand documents directly from pixels?**

| Product | Vision-Based? | Details |
|---------|--------------|---------|
| Basis | Unknown | Uses LLMs but unclear if vision-based. |
| DataSnipper | No | OCR + NLP pipeline. Pre-trained models. |
| Fieldguide | Unknown | "AI-native" but no public detail on vision vs. OCR. |
| Trullion | Partial | Extracts from PDFs but appears to use OCR-based extraction. |
| CaseWare/Extractly | No | OCR-based extraction. |
| Docugami | Yes | Multi-modal inputs in vision and text domains. Family of LLMs trained with both modalities. |
| Accrual | Partial | Handles photos, handwritten notes. Implies some vision capability. |

**Verdict:** Docugami and Accrual have vision components. The broader industry is shifting toward multimodal LLMs (GPT-4V, Claude, Gemini) for document understanding, but most financial-specific tools still rely on OCR pipelines because they need deterministic extraction for audit trails. Vision-based understanding is emerging but not yet the norm in financial document tools.

### Financial Entity Knowledge Graph

**Does any tool maintain a persistent knowledge graph of financial entities and their relationships?**

| Product | Knowledge Graph? | Details |
|---------|-----------------|---------|
| Docugami | Yes (generic) | Core technology is document-to-knowledge-graph. But not financial-entity-specific. |
| Rogo | Partial | Research platform likely has entity relationships, but not exposed as a graph product. |
| Everyone else | No | None maintain a persistent, queryable graph of financial entities across documents. |

**Verdict:** Docugami is the only commercial product building document knowledge graphs, but they're horizontal/generic. No financial-specific entity knowledge graph product exists. The FinDKG research project (see Section 3) is the closest academic analog but focused on public market news, not private company financial documents.

---

## 3. Academic & Research Projects

### Financial Document Understanding

#### HierFinRAG (February 2026)
- **Paper:** "Hierarchical Multimodal RAG for Financial Document Understanding"
- **Innovation:** Table-Text Graph Neural Network (TTGNN) that models semantic and structural dependencies between table cells and corresponding text. Symbolic-Neural Fusion module routes queries between neural generator and symbolic calculator.
- **Results:** 82.5% accuracy on FinQA (vs. 76.0% for GPT-4o Code Interpreter). 74.0% on FinanceBench (vs. 48.0% GPT-4o).
- **Relevance:** First hierarchical RAG specifically designed for financial documents. Models cross-references and accounting constraints. Does NOT do cross-document analysis - operates within single documents.
- **Source:** [MDPI Informatics](https://www.mdpi.com/2227-9709/13/2/30)

#### DocLLM by JPMorgan (January 2024)
- **Paper:** "DocLLM: A layout-aware generative language model for multimodal document understanding"
- **Innovation:** Layout-aware LLM that combines text semantics with spatial layout (bounding box information) without expensive image encoders. Handles irregular layouts and mixed content.
- **Results:** Outperforms equivalent models on 14 of 16 known-task datasets.
- **Relevance:** Demonstrates vision-adjacent document understanding (uses spatial layout, not raw pixels). Targets forms, invoices, receipts, reports, contracts. Not specifically financial cross-referencing.
- **Source:** [arXiv 2401.00908](https://arxiv.org/abs/2401.00908)

#### FinDKG - Financial Dynamic Knowledge Graph (July 2024)
- **Paper:** "Dynamic Knowledge Graphs with Large Language Models for Detecting Global Trends in Financial Markets"
- **Innovation:** LLM-powered construction of dynamic knowledge graphs from ~400K financial news articles. KGTransformer for temporal graph learning. 15 relationship types, 12 entity types.
- **Results:** Outperforms thematic ETFs on trend detection.
- **Relevance:** Closest academic work to a "financial entity knowledge graph." But built from news articles, not financial statements. Public markets focus, not private company documents.
- **Source:** [arXiv 2407.10909](https://arxiv.org/abs/2407.10909)

#### Stanford CS231N - Computer Vision for Financial Statement Analysis (2025)
- **Paper:** Student project final report applying computer vision to financial documents.
- **Relevance:** Demonstrates academic interest in vision-based financial document understanding. Student project, not a research breakthrough.
- **Source:** [Stanford CS231N](https://cs231n.stanford.edu/2025/papers/text_file_841723812-CS_231N_Final_Report.pdf)

#### MultiFinRAG (2026)
- **Paper:** "An Optimized Multimodal Retrieval-Augmented Generation Framework for Financial Question Answering"
- **Relevance:** Another RAG system for financial documents. Further evidence the field is active but focused on single-document or single-corpus QA, not cross-document memory.
- **Source:** [arXiv 2506.20821](https://arxiv.org/abs/2506.20821)

### Forensic Accounting & Fraud Detection AI

The academic literature on AI in forensic accounting (2024-2025) is extensive but primarily focused on:

- Anomaly detection in transaction data (not document analysis)
- Network analysis for mapping financial crime networks
- NLP for unstructured financial text classification
- Systematic reviews synthesizing the field (256+ peer-reviewed publications through early 2025)

**Key gap in academia:** No major published work on **persistent cross-document financial entity memory** - the concept of an AI system that builds cumulative understanding of a company's finances across multiple documents received over time.

---

## 4. Hackathon Prior Art

### Direct Matches Found

**SAIL (DevNetwork AI+ML Hackathon 2025):** "Automates financial document analysis, cutting processing time from hours to minutes, lets analysts directly talk to data." Standard document extraction + chat interface. No cross-document memory.

### Related But Different

- **Swift Hackathon 2024:** BNY built an AI-powered STP decision engine for post-trade custody - focused on transaction processing, not document understanding.
- **FinArva AI 2025 (AWS-sponsored):** Indian hackathon focused on financial product distribution - different domain.
- **Finovate Hacks:** Broad fintech hackathon, no specific document memory projects surfaced.

### Assessment

Searching Devpost, hackathon galleries, and fintech hackathon winners for 2024-2025 reveals:

- **Abundant:** Document extraction tools, financial chatbots, AI assistants that answer questions about uploaded PDFs.
- **Common:** Single-document QA, table extraction, financial report summarization.
- **Rare:** Cross-document intelligence, entity resolution across financial documents.
- **Not found:** Persistent document memory that accumulates understanding over time. Knowledge graph construction from financial document sets. Automatic cross-document discrepancy detection for financial data.

The typical hackathon financial AI project is: "Upload a 10-K/financial statement, ask questions about it." This is well-trodden ground.

---

## 5. Genuine Novelty Assessment

### What IS genuinely novel about "Document Memory"

**1. Persistent, accumulating financial entity model - NOVEL**
No commercial product or hackathon project builds a system where each new document makes the overall understanding of a company's finances richer and more complete. Existing tools process documents in isolation or within a single session. The concept of a financial "memory" that grows over time is genuinely unoccupied territory.

**2. Proactive cross-document discrepancy detection across heterogeneous document types - MOSTLY NOVEL**
Trullion checks FS consistency across versions. Inscribe cross-references within loan applications. CaseWare/Extractly validates against workpapers. But none proactively flag "the revenue in this bank statement doesn't match the P&L, and neither matches the tax return" across completely different document types. This cross-type discrepancy detection is genuinely underserved.

**3. Financial entity knowledge graph from private company documents - NOVEL**
FinDKG builds knowledge graphs from news articles. Docugami builds generic document knowledge graphs. Nobody builds financial entity graphs (companies, accounts, amounts, periods, relationships) from the messy private company documents that arrive in a due diligence or audit engagement.

### What is NOT novel (don't claim these)

**1. AI document extraction from financial documents - EXTREMELY CROWDED**
DataSnipper, CaseWare/Extractly, Basis, Trullion, Rogo, F2, Accrual, and dozens more all extract data from financial documents. This is table stakes.

**2. Chat-with-your-documents interface - COMMODITY**
Every product above has or is adding a "ask questions about your documents" feature. DataSnipper's DocuMine, Fieldguide's Agentic Chat, Trullion's Trulli, Rogo's entire interface. Hackathon judges have seen this a hundred times.

**3. Vision-based document understanding - EMERGING BUT NOT NOVEL**
Docugami does it. Accrual does it. The multimodal LLM providers (OpenAI, Anthropic, Google) all support it. Academic papers are abundant. Using GPT-4V or Claude to read a document is not a differentiator.

**4. AI agents for accounting workflows - HEAVILY FUNDED**
Basis ($1.15B), Fieldguide ($700M), Campfire ($100M), Accrual ($75M) are all building this. An AI agent that "does accounting tasks" is not novel in April 2026.

### Partially Novel / Needs Careful Framing

**1. Cross-document consistency as a forensic tool - PARTIALLY NOVEL**
Inscribe does this for fraud detection in lending. Trullion does version-to-version FS comparison. The novel angle is applying this to FDD/advisory - where an analyst receives 50+ documents over weeks and needs to verify they tell a consistent story.

**2. Document-type-aware understanding - PARTIALLY NOVEL**
F2 has impressive Excel formula chain understanding. Trullion understands lease schedules and revenue schedules specifically. The novel angle would be understanding the relationships BETWEEN document types (this bank statement should reconcile with this GL, which should flow into this tax return).

---

## 6. Positioning Recommendations

### Lead With: "Document Memory" as a Temporal Intelligence Problem

Frame the project as solving a fundamentally different problem than extraction or chat. The key insight:

> "Every AI tool in this space treats each document as an independent event. We treat documents as evidence that accumulates into a living understanding of a company's financial reality - and we flag when new evidence contradicts what we already know."

### Specific Language to Use

- **"Temporal financial intelligence"** - emphasizes the time dimension that no competitor addresses
- **"Accumulating understanding"** - implies the system gets smarter, not just processes more
- **"Cross-document contradiction detection"** - specific, testable, impressive
- **"Financial entity memory"** - the knowledge graph framing, made accessible
- **"The system remembers what it learned from your P&L when it reads your bank statement"** - concrete example that lands immediately

### Specific Language to Avoid

- **"AI document extraction"** - commodity, sounds like DataSnipper/Extractly
- **"Chat with your financial documents"** - every hackathon has this
- **"Automated due diligence"** - sounds like Rogo/F2/Finsider, triggers "why not just use X?"
- **"AI accounting agent"** - sounds like Basis/Fieldguide, $2B+ in competitors
- **"Financial document AI"** - too generic, doesn't communicate the novel angle

### Demo Strategy

The demo should show the **temporal accumulation** and **contradiction detection**, not extraction:

1. Feed Document 1 (e.g., a P&L). System builds initial understanding. "The system now knows Company X had $2.3M revenue in Q3."
2. Feed Document 2 (e.g., a bank statement). System enriches understanding. "The system corroborates $2.3M revenue with $2.1M in deposits and notes $200K in outstanding receivables."
3. Feed Document 3 (e.g., a tax filing). System detects discrepancy. "WARNING: Tax filing reports $1.8M revenue for Q3. This contradicts P&L ($2.3M) and bank deposits ($2.1M). Possible: revenue recognition timing difference or reporting error. Recommend investigation."

This demo sequence is dramatically different from "upload a document, ask a question" and would be memorable to judges.

### Competitive Positioning Slide

If the hackathon allows a competitive landscape slide:

```
                    Single-Document        Multi-Document        Temporal Memory
                    Intelligence           Intelligence          + Contradiction

Extraction:         DataSnipper            ---                   ---
                    Extractly
                    Accrual

Chat/QA:            Trullion               ---                   ---
                    DocuMine
                    Rogo

Fraud Detection:    ---                    Inscribe              ---
                                           (lending only)

Audit Testing:      Fieldguide             CaseWare              ---
                    Basis                  (workpaper validation)

Our Project:        ---                    ---                   "Document Memory"
                                                                 (financial entity
                                                                  knowledge graph)
```

The visual makes clear: the entire industry is in the left two columns. The right column is empty. That's where we play.

### Emphasize the Forensic Accounting Angle

Forensic accounting / analytical review is an underserved use case that resonates with judges:

- "Financial statement fraud costs $4.7 trillion annually" (ACFE Report to the Nations)
- "Average fraud scheme runs 12 months before detection" (same source)
- "An AI that remembers everything it's read about a company and flags contradictions is essentially an automated forensic analyst that never forgets and never gets tired"

### Downplay / Don't Mention

- The extraction pipeline details (judges don't care, and it sounds like everyone else)
- The vision model architecture (using multimodal LLMs is not differentiating)
- Specific accounting standards compliance (too niche for hackathon judges)
- The scale of the knowledge graph (hackathon prototypes won't have scale to brag about)

---

## Appendix: Funding Summary

Total VC deployed into AI + accounting/financial documents (2025-2026):

| Company | Amount | Valuation | Category |
|---------|--------|-----------|----------|
| Basis | $134M | $1.15B | AI accounting agents |
| Rogo | $165M | $750M | AI financial research |
| Fieldguide | $125M | $700M | Audit/advisory platform |
| Campfire | $100M | Undisclosed | AI-native ERP |
| Numeric | $89M | Undisclosed | Close management |
| Accrual | $75M | Undisclosed | AI tax prep/review |
| DataSnipper | Undisclosed | Undisclosed ($90M+ ARR) | Audit automation |
| Canoe | $36M Series C | Undisclosed | Alt doc processing |
| F2.ai | $10M | Undisclosed | PE due diligence AI |
| Keye | $5M | Undisclosed | PE due diligence AI |
| **Total** | **$700M+** | | |

The market is real and heavily funded. The gap is specific: temporal intelligence across documents.

---

## Sources

- [Basis - SiliconANGLE](https://siliconangle.com/2026/02/24/ai-accounting-startup-basis-secures-100m-1-15b-valuation-firms-adopt-agent-based-workflows/)
- [Basis - OpenAI case study](https://openai.com/index/basis/)
- [DataSnipper $1.4B productivity savings](https://www.prnewswire.com/news-releases/datasnipper-delivers-1-4b-in-productivity-savings-in-2025-as-audit-and-finance-enter-the-ai-era-302661257.html)
- [DataSnipper AI product page](https://www.datasnipper.com/product/ai)
- [Fieldguide Series C](https://www.cpapracticeadvisor.com/2026/02/02/fieldguide-raises-75m-series-c-round-to-boost-audit-and-advisory-firms-agentic-ai-capabilities/177323/)
- [Fieldguide Field Agents](https://www.fieldguide.io/blog/introducing-field-agents-powering-the-future-of-audit-and-advisory-with-ai)
- [Trullion audit product](https://trullion.com/products/audit/)
- [CaseWare Extractly](https://www.caseware.com/products/extractly)
- [CaseWare awards](https://www.globenewswire.com/news-release/2026/03/19/3259237/0/en/Caseware-Secures-Dual-Honours-FinTech-Breakthrough-Award-Winner-and-Accounting-Today-Top-New-Products.html)
- [Docugami product](https://www.docugami.com/product)
- [Docugami MCP Server](https://www.docugami.com/blog/mcp-server)
- [Auditoria.ai growth](https://www.auditoria.ai/pr-auditoria-closes-record-fiscal-year-with-accelerating-growth-and-expanding-global-footprint/)
- [Rogo Series C](https://fintech.global/2026/01/28/rogo-raises-75m-series-c-to-scale-ai-finance-platform/)
- [Rogo product](https://rogo.ai/product)
- [Finsider.ai launch](https://www.globenewswire.com/news-release/2025/09/29/3158088/0/en/Finsider-ai-Launches-Quality-of-Earnings-Automation-Software-AI-Powered-QoE-Reports-Platform-Delivers-60-Faster-Due-Diligence-for-M-A-Deals.html)
- [Inscribe 2026 fraud report](https://www.inscribe.ai/reports/2026-document-fraud-report)
- [Inscribe AI Risk Agents](https://www.inscribe.ai/ai-risk-agents)
- [F2.ai platform](https://www.f2.ai/)
- [Keye launch](https://www.finextra.com/newsarticle/47143/keye-launches-ai-co-pilot-for-private-equity-due-diligence)
- [Campfire Series B](https://www.prnewswire.com/news-releases/campfire-raises-65-million-series-b-to-redefine-how-finance-works-in-the-ai-era-302585077.html)
- [Campfire LAM model](https://campfire.ai/blog/introducing-LAM-the-first-erp-native-ai-model-built-for-accounting)
- [Accrual launch](https://www.cpapracticeadvisor.com/2026/02/05/startup-accrual-officially-launches-with-75m-in-funding-to-bring-ai-native-automation-to-accounting/177600/)
- [Numeric Series B](https://www.prnewswire.com/news-releases/numeric-raises-51m-series-b-expanding-from-close-management-to-comprehensive-finance-platform-302619774.html)
- [HierFinRAG paper](https://www.mdpi.com/2227-9709/13/2/30)
- [DocLLM paper](https://arxiv.org/abs/2401.00908)
- [FinDKG paper](https://arxiv.org/abs/2407.10909)
- [Stanford CS231N financial vision](https://cs231n.stanford.edu/2025/papers/text_file_841723812-CS_231N_Final_Report.pdf)
- [Document AI trends 2026](https://artificio.ai/blog/document-ai-trends-2026-from-ocr-to-agentic-processing)
- [LLMs vs OCR for extraction](https://vellum.ai/blog/document-data-extraction-llms-vs-ocrs)
- [AI in forensic accounting](https://www.citrincooperman.com/In-Focus-Resource-Center/Enhancing-Forensic-Accounting-with-Artificial-Intelligence-AI-and-Machine-Learning-ML)
- [Discrepancy AI](https://www.discrepancyai.com/)
