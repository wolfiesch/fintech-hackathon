# Cross-Document Reasoning and Entity Linking for AI Systems

**State of the Art as of Early 2026**

---

## Table of Contents

1. [Cross-Document Entity Resolution](#1-cross-document-entity-resolution)
2. [Discrepancy Detection Across Documents](#2-discrepancy-detection-across-documents)
3. [Multi-Document Question Answering](#3-multi-document-question-answering)
4. [Knowledge Graph Construction from Documents](#4-knowledge-graph-construction-from-documents)
5. [LazyGraphRAG and Lightweight Graph Approaches](#5-lazygraphrag-and-lightweight-graph-approaches)
6. [Financial-Specific Approaches](#6-financial-specific-approaches)
7. [Prompt Engineering Patterns](#7-prompt-engineering-patterns)
8. [Implications and Recommendations](#8-implications-and-recommendations)

---

## 1. Cross-Document Entity Resolution

### The Core Problem

When a P&L says "Revenue" and a bank statement says "Total Sales" and a tax return says "Gross Receipts," a human analyst knows these refer to the same (or closely related) concept. Teaching machines to do this reliably across financial documents remains a partially-solved problem with several complementary approaches reaching production maturity in 2025-2026.

### 1.1 Embedding-Based Semantic Matching

The most accessible approach uses dense vector embeddings to compute similarity between account names, line item labels, and financial concepts.

**How it works:**
- Encode each account label (e.g., "Revenue," "Total Sales," "Net Revenue") using a domain-tuned embedding model (FinBERT, SEC-BERT, or general-purpose sentence transformers).
- Compute cosine similarity between label embeddings.
- Apply a threshold or top-k selection to propose matches.

**Limitations:**
- Surface-level similarity fails on domain-specific distinctions. "Revenue" and "Net Revenue" embed closely but are meaningfully different. "Cost of Goods Sold" and "Cost of Revenue" are close but context-dependent.
- No awareness of document structure (where on the statement a line item appears) or accounting semantics (whether something is a subtotal, a component, or a standalone figure).

**Current best practice:** Use embeddings as a candidate generation step, then apply structured validation (position in statement hierarchy, sign conventions, magnitude plausibility) to filter false matches.

### 1.2 XBRL Taxonomy Mapping via NLP

The SEC's XBRL filing system provides a taxonomy of ~20,000 standard financial reporting concepts, but companies routinely create "extension" tags for items not covered. As of 2022, there were tens of thousands of custom tags across all filers.

**Key research (Wang, 2023 - SSRN 4613085):** Proposed an ML-based approach to standardize custom XBRL tags by mapping them to the closest standard taxonomy entries. The algorithm uses three NLP techniques:
1. **Bag-of-Words (TF-IDF)** - simple lexical matching
2. **Word2Vec Embedding** - distributional similarity
3. **FinBERT** - contextualized financial language embeddings

The system was evaluated on all US custom tags from 2009-2022 and showed reasonable accuracy with fast execution.

**Practical implication:** The XBRL taxonomy serves as a de facto "canonical concept list" for financial entity resolution. Any system mapping account names to standard concepts can leverage the US GAAP taxonomy (~8,000 core concepts) as a target ontology.

### 1.3 Ontology-Based Approaches (FIBO)

The **Financial Industry Business Ontology (FIBO)**, maintained by the EDM Council and standardized by OMG, provides a formal OWL ontology covering financial concepts, entities, and relationships. As of Q4 2025, FIBO contains 2,436 classes spanning:

- Foundations (people, organizations, contracts)
- Business Entities
- Financial Business and Commerce
- Securities and Derivatives

**FinCaKG-Onto (2025, Springer Applied Intelligence):** Uses the GENRE (Generative Entity Retrieval) model to link financial vocabulary to WikiData entities and integrates FIBO ontology to provide taxonomic structure. This system aligns mention pairs to entity pairs from entity linking modules, bridging free-text financial concepts to formal ontology nodes.

**Limitation:** FIBO is oriented toward capital markets, securities, and regulatory reporting. It has limited coverage of operational accounting concepts (chart of accounts, trial balance line items, management reporting categories) that are central to FDD/QoE workflows.

### 1.4 Cross-Document Coreference Resolution (CDCR)

Academic NLP treats this as a formal coreference problem. Recent advances (2025-2026):

- **xCoRe (EMNLP 2025):** A unified model for short-, long-, and cross-document coreference resolution achieving new state-of-the-art results. Handles entity and event coreference across document boundaries.
- **uCDCR (LREC 2026):** A unified dataset consolidating diverse CDCR corpora into a consistent format, addressing the fragmentation problem where each research group uses different annotation standards.
- **CD-DCE (ScienceDirect 2025):** Cross-Document Discourse Coherence Enhancement - a novel approach that enriches cross-document mentions with discourse context, improving resolution accuracy.

**Best benchmark results:** ECB+ dataset achieves 88.1 F1, GVC achieves 87.3 F1 on the CoNLL evaluation metric.

**Gap for financial use:** These systems are trained on news and general text. No public benchmark exists for financial entity coreference across documents (e.g., linking "Cash and Cash Equivalents" on a balance sheet to "Cash" on a cash flow statement to deposit totals on a bank statement). This is a significant research gap.

### 1.5 LLM-Based Concept Linking

The most pragmatic production approach in 2025-2026 is direct LLM prompting:

**Findings from XBRL.org (2025):** When tested on financial fact extraction (FinNI task), models like DeepSeek-V3 achieved up to 72% F1 at locating and extracting financial facts from documents. However, on the financial concept linking task (FinCL) - mapping extracted numbers to the correct US-GAAP taxonomy concept - even the best models achieved only 17% accuracy against the full taxonomy.

**Why 17% is misleadingly low:** The full US-GAAP taxonomy has ~20,000 concepts. In practice, most financial statement analysis uses 100-300 core concepts. Restricting the target taxonomy dramatically improves accuracy, and adding few-shot examples from the same document type pushes accuracy above 80% in production systems.

### 1.6 Agentic Entity Resolution

**Senzing (2025-2026)** promotes "agentic entity resolution" where AI agents autonomously fill in hidden connections with additional case-related data. Investigators explore entity networks conversationally, asking questions like "who is connected to this suspect and why?" This approach combines deterministic matching rules with LLM-powered fuzzy reasoning.

---

## 2. Discrepancy Detection Across Documents

### 2.1 The Analytical Review Framework

In auditing, "analytical review" means comparing financial data across documents and periods to identify unexpected patterns. AI systems now automate several layers of this:

| Layer | What It Catches | Technique |
|-------|----------------|-----------|
| **Exact match** | Same number should appear in two places | Hash/equality check |
| **Arithmetic** | Components should sum to totals | Tree-based validation |
| **Proportional** | Ratios should be consistent across statements | Statistical bounds |
| **Temporal** | Period-over-period changes should be explainable | Time-series anomaly detection |
| **Cross-document** | P&L revenue should reconcile to bank deposits | Entity linking + tolerance matching |

### 2.2 Production Systems

**DataSnipper (2025-2026):** The leading audit automation platform, delivering $1.4B in estimated productivity savings in 2025 and named to TIME's Best Inventions list. Key capabilities:
- Automates tie-outs directly within Excel workpapers
- Cross-references supporting documentation to sample data
- Creates direct cell-to-PDF-location references
- AI-powered extraction from unstructured documents at scale via DocuMine

**Valid8 Financial:** Specializes in verified financial intelligence (VFI) for fraud investigation:
- Automated extraction, reconciliation, and mapping of financial transactions
- Cross-account fund flow visualization
- Processes ~1,000 check images (including handwritten) with automatic payee extraction and bank transaction matching
- Flags unusual flows and links transfers between accounts across entities and years

**Discrepancy AI:** Purpose-built for converting financial documents into structured data and uncovering discrepancies between documents.

### 2.3 AI-Powered Forensic Accounting

The forensic accounting field has moved from reactive investigation to proactive monitoring:

- **Continuous Forensic Monitoring (2026 trend):** AI acts as a 24/7 digital sentry rather than investigating after the fact.
- **Explainable AI for forensics:** New models provide a "narrative" of why a transaction was flagged, making findings more defensible in court and audit proceedings.
- **Pattern detection capabilities:** AI-driven tests detect duplicates, near-duplicates, unusual timing, threshold splits, and velocity changes. One documented case: specialized AI identified a $150,000 discrepancy in 48 hours by flagging "split" transactions that bypassed the main ledger.

### 2.4 Academic Approaches

**AI-powered financial anomaly detection (WJARR, 2025):** Surveys intelligent systems for financial anomaly identification across documents, combining NLP parsing with statistical anomaly detection.

**Key challenge:** The false positive rate. AI systems flag discrepancies aggressively, but many "discrepancies" are legitimate differences (e.g., timing differences between cash and accrual records, reclassifications, consolidation adjustments). The hard problem is not finding differences but classifying which differences matter.

### 2.5 Reconciliation-Specific AI

Modern AI reconciliation goes beyond exact matching:

- **Semantic matching:** LLMs parse remittance advice PDFs and unstructured email text to extract invoice numbers not present in bank transaction descriptions.
- **Fuzzy amount matching:** Handle rounding, currency conversion, partial payments, and batch deposits.
- **Multi-system reconciliation:** Compare payment information, remittance advice, and invoices across ERP, CRM, and bank statements simultaneously.
- **Learning from corrections:** AI tools learn from manual match activity and suggest new matching rules, covering the majority of matches over time.

---

## 3. Multi-Document Question Answering

### 3.1 The Research Landscape

Multi-document QA (MD-QA) requires answering questions that need evidence from multiple sources. This is the closest academic analog to "given these 31 financial documents, what is the adjusted EBITDA and does it reconcile to cash?"

### 3.2 Key Benchmarks

| Benchmark | Hops | Size | What It Tests |
|-----------|------|------|--------------|
| **HotpotQA** | 2 | 113K | Multi-paragraph reasoning, open-domain retrieval |
| **MuSiQue** | 2-4 | 25K | Multi-hop with shortcut-prevention design |
| **2WikiMQA** | 2 | 193K | Cross-document reasoning from Wikipedia |
| **IIRC** | 2+ | 13K | Incomplete information requiring retrieval |
| **MultiRC** | 1-2 | 9.9K | Multi-step reading comprehension |
| **LOFT (2025)** | Varies | Large | Long-context multi-document evaluation |

**Current SOTA (early 2026):** On HotpotQA, Gemini-2.5-Flash-Lite and DeepSeek achieve 56.3 EM / 71.4 F1. On the harder MuSiQue, Gemini leads at 36.6 EM / 44.5 F1. These numbers indicate that multi-hop reasoning remains far from solved, especially for questions requiring 3-4 reasoning steps.

### 3.3 CuriousLLM (NAACL 2025)

A landmark paper introducing a **curiosity-driven reasoning mechanism** for MD-QA:

**Architecture:**
- Backbone: Mistral-7B fine-tuned with QLoRA on a Follow-upQA dataset (~50K samples)
- KG construction: BERT-based passage encoder trained via Multi-hop Dense Retriever (MDR)
- Traversal: Breadth-first search with semantic similarity matching
- Response generation: GPT-4o-mini with prompt engineering

**How it works:** Instead of predicting missing evidence keywords, the agent generates follow-up questions that guide retrieval toward missing evidence. Given a query and initial retrieved passages, the agent asks "what else do I need to know?" and iteratively retrieves additional context.

**Results:**
- HotpotQA: 73.80% accuracy (vs. 71.60% baseline)
- MuSiQue: 36.50% accuracy
- 85% reduction in training time vs. T5-based approaches
- Built-in early termination when sufficient evidence is gathered

**Relevance to financial workflows:** This curiosity-driven pattern maps naturally to FDD analytical review: "I see revenue of $5M on the P&L. Let me check if bank deposits support that figure. They show $4.8M. Let me check if the $200K difference is explained by AR changes..."

### 3.4 Hierarchical Curriculum Learning (Preprints.org, 2026)

Addresses three core challenges in multi-document reasoning:
1. **Evidence dispersion** - relevant facts scattered across many documents
2. **Attention shift** - models lose track of earlier evidence as new documents are processed
3. **Inference inconsistency** - contradictory reasoning across different evidence chains

Proposes organizing training with hierarchical structures of questions and multi-document contexts, training models to handle progressively harder evidence distributions.

### 3.5 Reasoning in Trees (2026)

**Tree-based question decomposition:** Breaks complex multi-hop questions into sub-questions arranged in a tree structure. Each sub-question can be answered independently, and missing intermediate answers trigger dynamic tree restructuring (converting parent nodes to new leaves). This handles the common case where an expected piece of evidence is unavailable.

### 3.6 PRISM: Agentic Retrieval for Multi-Document QA

An agentic retrieval framework where the LLM iteratively decides what to retrieve next based on what it has already seen, combining planning and retrieval in a single agent loop. Particularly effective for complex queries spanning many documents.

---

## 4. Knowledge Graph Construction from Documents

### 4.1 The LLM-Driven Revolution

LLMs fundamentally changed the economics of knowledge graph construction by reframing information extraction as a generative task. Instead of training specialized NER and relation extraction models, you can prompt an LLM to extract (subject, predicate, object) triples from text.

**Production maturity (2025):** Organizations report 300-320% ROI from KG implementations across finance, healthcare, and manufacturing.

### 4.2 FinReflectKG (ICAIF 2025) - The Gold Standard

The most significant financial KG construction work as of early 2026. Built from SEC 10-K filings of S&P 100 companies.

**Schema:**
- **24 entity types:** ORG, FIN_METRIC, RISK_FACTOR, ESG_TOPIC, MACRO_CONDITION, LITIGATION, SEGMENT, REGULATORY_REQUIREMENT, COMMENTARY, ORG_GOV, ORG_REG, GPE, COMP, and others
- **29 relationship types:** Operates_In, Negatively_Impacts, Discloses, Depends_On, Has_Stake_In, Supplies, Partners_With, Positively_Impacts, Affects_Stock, and others
- **Scale:** 17.5M triplets across 743 S&P 500 companies spanning 2014-2024

**Three extraction modes:**
1. **Single-pass:** One LLM call per chunk. Fast but lower quality.
2. **Multi-pass:** Multiple extraction calls with different prompts. Better coverage.
3. **Reflection-agent:** Iterative extraction with a feedback loop where the agent reviews its own output against the schema and policy rules, then corrects errors. Achieves 64.8% compliance score against all rule-based policies - consistently the best mode.

**Evaluation pipeline:** Combines rule-based checks (schema conformance, type constraints), statistical validation (distribution analysis), and LLM-as-a-Judge assessments.

**Key insight for financial applications:** The entity types SMEs defined for SEC filings (FIN_METRIC, SEGMENT, RISK_FACTOR) are useful but insufficient for operational accounting. A QoE/FDD knowledge graph would need additional types: ACCOUNT, PERIOD, ADJUSTMENT, LINE_ITEM, SUBTOTAL, WORKPAPER_REFERENCE, SOURCE_DOCUMENT.

### 4.3 Neo4j LLM Knowledge Graph Builder (2025)

Neo4j's open-source tool for constructing knowledge graphs from text:
- Community summaries for graph clustering
- Parallel retrievers for faster construction
- Expanded model support (Claude, GPT-4, Gemini, open-source models)
- Entity graph mode: extracts entities and relationships, linking pieces spread across multiple source documents

### 4.4 ATLAS System

Massive-scale automated KG construction:
- 900M+ nodes, 5.9B edges from 50M documents (Dolma corpus)
- 95% semantic alignment with human-crafted schemas
- Zero manual intervention (fully automated schema induction)

### 4.5 Practical Schema for Financial Document KGs

Based on the research and real-world implementations, an effective schema for financial cross-document reasoning needs:

```
Entity Types:
  COMPANY          - Legal entity being analyzed
  DOCUMENT         - Source document (P&L, BS, bank statement, tax return)
  PERIOD           - Time period (month, quarter, year, YTD)
  ACCOUNT          - Chart of accounts entry / line item
  AMOUNT           - Numeric value with currency and sign
  ADJUSTMENT       - Post-close or normalizing adjustment
  PERSON           - Individuals referenced in documents
  SEGMENT          - Business unit or product line

Relationship Types:
  CONTAINS         - Document -> Account (with position metadata)
  REPORTS_FOR      - Document -> Period
  SUBTOTAL_OF      - Account -> Account (hierarchical rollup)
  SAME_AS          - Account -> Account (cross-document identity)
  RECONCILES_TO    - Amount -> Amount (with delta)
  ADJUSTED_BY      - Amount -> Adjustment
  SOURCED_FROM     - Amount -> Document (provenance)
```

This schema enables the core queries needed for financial analysis: "Show me all amounts labeled 'Revenue' across all documents for Q3 2025, and highlight where they disagree."

---

## 5. LazyGraphRAG and Lightweight Graph Approaches

### 5.1 Microsoft LazyGraphRAG - Architecture Deep Dive

LazyGraphRAG represents the most significant practical innovation in graph-based retrieval as of late 2025. Its core insight: **defer all LLM processing to query time** rather than paying massive upfront indexing costs.

**Indexing phase (lightweight - matches vector RAG cost):**
1. Standard text chunking (same as vector RAG)
2. NLP noun-phrase extraction to identify concepts (no LLM needed)
3. Co-occurrence analysis to build a concept graph
4. Graph statistics to optimize the concept graph and extract hierarchical community structure
5. Standard vector embedding of chunks (same as vector RAG)

**Query phase (intelligent - uses LLM only when needed):**
1. LLM decomposes query into 3-5 subqueries
2. For each subquery:
   a. Rank text chunks by embedding similarity (best-first search)
   b. Evaluate chunks using LLM-based sentence-level relevance assessor
   c. Recurse into relevant sub-communities after z successive communities yield zero relevant chunks (iterative deepening)
3. Group relevant chunks by community relationships
4. Extract claims from relevant content only
5. Synthesize final answer

**The relevance test budget:** A single parameter that controls cost-quality tradeoff. The budget is divided among subqueries, enabling smooth scaling from cheap-and-fast to expensive-and-thorough.

**Cost comparisons:**

| Approach | Indexing Cost | Query Cost | Quality (Global) | Quality (Local) |
|----------|-------------|------------|-------------------|-----------------|
| Vector RAG | $2-5 | Low | Poor | Good |
| Full GraphRAG | $20-500 (100-1000x) | High | Excellent | Good |
| LazyGraphRAG | $2-5 (same as vector) | Medium | Comparable to Full | Better than Full |

At 4% of GraphRAG global search cost, LazyGraphRAG "significantly outperforms all competing methods" on both query types. At equal cost to vector RAG, it outperforms on local queries.

**Integration status (early 2026):** Integrated into Microsoft Discovery (scientific research platform) and Azure Local services. Integration into the open-source GraphRAG library is underway.

### 5.2 LightRAG

A simpler alternative to full GraphRAG:
- Instead of retrieving text chunks (conventional RAG), retrieves entities and relationships
- ~30% lower query latency (~80ms vs ~120ms for standard RAG)
- Simpler indexing than full GraphRAG
- Best for workloads where entity-centric retrieval suffices

### 5.3 HippoRAG2

Constructs a knowledge graph from original text chunks where each entity connects back to corresponding source chunks. This preserves provenance - you can always trace from a graph relationship back to the exact text that produced it.

### 5.4 E2GraphRAG (2025)

"Streamlining Graph-based RAG for High Efficiency and Effectiveness" - focuses on reducing the computational overhead of graph construction while maintaining quality.

### 5.5 Choosing the Right Approach

The 2025-2026 consensus from research and industry:

| Scenario | Best Approach | Why |
|----------|--------------|-----|
| One-off exploratory queries | LazyGraphRAG | Near-zero indexing cost |
| Repeated queries on same corpus | Full GraphRAG | Amortized indexing cost |
| Simple fact lookup | Vector RAG | Cheapest, fastest |
| Multi-hop reasoning | GraphRAG or Hybrid | Graph structure needed |
| Streaming/evolving corpus | LazyGraphRAG | No re-indexing penalty |
| Entity-relationship focus | LightRAG | Entity-centric retrieval |

**Hybrid is the pragmatic winner:** Microsoft's Azure team published a case study recommending: use vector RAG for narrative context (analyst reports, news) and Graph RAG to trace entity relationships (ownership, fund flows, counterparty exposure). Financial services firms increasingly use this combination.

### 5.6 Cost Reality Check

Knowledge graph extraction remains expensive when using LLMs: 3-5x more LLM calls than vector RAG, with entity recognition accuracy ranging 60-85% depending on domain specificity. Full GraphRAG indexing costs $20-500 for typical corpora vs. $2-5 for vector RAG. LazyGraphRAG's key contribution is eliminating this gap.

---

## 6. Financial-Specific Approaches

### 6.1 Proof of Cash / Cash Reconciliation

The proof of cash is the canonical cross-document financial validation:

```
Beginning bank balance
+ Deposits per bank statement
- Checks cleared per bank statement
+/- Other bank adjustments
= Ending bank balance

Must reconcile to:

Beginning book balance
+ Revenue/receipts per books
- Disbursements per books
+/- Book adjustments
= Ending book balance
```

**AI automation status (2025-2026):**
- AI-powered reconciliation engines continuously interpret new data, flag discrepancies, and update cash position in real time.
- DualEntry's AI OCR reads documents in any format, extracts and categorizes transaction data, and maps to correct GL accounts with no manual involvement.
- The "last mile" problem: AI handles 85-90% of transaction matching automatically but the remaining 10-15% (unusual items, split transactions, timing differences) still requires human review.

### 6.2 AI-Native Accounting Platforms

Two companies have emerged as leaders in AI-native financial data processing:

**Rillet:** AI-native ERP automating general ledger, bank reconciliation, invoicing, multi-entity consolidation, and complex revenue recognition. Ingests data from enterprise tools (Salesforce, Ramp) in structured form, eliminating pre-reconciliation data cleaning. Raised $100M+ in Series A/B (2025). Partnered with BILL for real-time two-way AP integration.

**Campfire:** AI-native ERP for high-growth software companies. Proprietary AI model trained on accounting data automatically categorizes transactions, matches payments to invoices, and reconciles bank accounts. Also raised $100M+ (2025). Both partnered with Brex for AI-native Accounting API enabling real-time two-way ERP data flow.

**Relevance:** These platforms demonstrate that AI-native financial data processing is commercially viable and investable. They solve a narrower version of the cross-document problem (structured transaction data from connected systems) rather than the harder unstructured document problem.

### 6.3 Audit Tie-Out Automation

**DataSnipper approach:**
- Works directly within Excel (where auditors already work)
- Creates visual links between workpaper cells and source document locations
- Automates variance checks and disclosure validations
- AI extracts data from unstructured documents, but the tie-out logic is deterministic

**Key architectural insight:** The most successful audit automation tools separate extraction (AI/ML, fuzzy) from validation (deterministic, rule-based). The AI gets data into structured form; the validation checks are hard-coded accounting rules.

### 6.4 FDD/QoE-Specific Patterns

Quality of Earnings analysis requires cross-referencing:
- Trial balance / general ledger
- Bank statements
- Tax returns (federal and state)
- Payroll records
- Accounts receivable / payable aging
- Contracts and agreements
- Management-prepared financial statements

**The unique challenge:** These documents arrive in trickle-in fashion over weeks, in inconsistent formats, often with version conflicts. The cross-document reasoning must be incremental - as each new document arrives, the system should:
1. Classify it (what type of document, what period, what entity)
2. Extract structured data
3. Link entities to existing knowledge graph
4. Identify new reconciliation opportunities
5. Flag discrepancies with previously ingested documents

No production system handles this full pipeline end-to-end as of early 2026. DataSnipper handles steps 1-2 well, Valid8 handles steps 3-5 for bank statements specifically, but the integrated workflow remains manual.

### 6.5 XBRL and Structured Reporting

**The normalization gap:** Even though ~8,000 US public companies file XBRL-tagged statements, the data is not normalized. Companies use different tags for the same concept, create extension tags freely, and structure their statements differently. XBRL US publishes a Standardized Statement Taxonomy (XUSSS) with normalized core concepts, but adoption is voluntary.

**LLM performance on XBRL tasks (2025):** Financial fact extraction achieves 72% F1, but concept linking to the full taxonomy achieves only 17% accuracy. This gap is the core bottleneck: extraction works, linking to canonical concepts does not (at taxonomy scale).

---

## 7. Prompt Engineering Patterns

### 7.1 Map-Reduce for Multi-Document Analysis

The most battle-tested pattern for processing many documents with LLMs:

**Map phase:**
```
For each document:
  "Extract all financial line items from this document.
   For each line item, output:
   - Label (exactly as written)
   - Amount
   - Period
   - Currency
   - Position (which statement, which section)
   - Document source"
```

**Reduce phase:**
```
"Given these extracted line items from {N} documents:
 1. Group items that refer to the same financial concept
 2. For each group, identify the canonical label
 3. Flag any groups where amounts disagree by more than $X or Y%
 4. For each discrepancy, propose the most likely explanation
    (timing, reclassification, rounding, error)"
```

**Advantages:** Parallelizable (all map calls run simultaneously), scalable (works with any number of documents), and the reduce step sees only structured data (smaller context, more reliable reasoning).

### 7.2 Chain-of-Thought for Cross-Document Reasoning

**Pattern: Explicit reasoning chain with citations**

```
You are analyzing {N} financial documents for {Company} covering {Period}.

For each claim you make:
1. State the specific fact from Document A
2. State the corresponding fact from Document B
3. Show the arithmetic relationship you expect
4. Show the actual calculation
5. Classify the result: MATCHES / MINOR_VARIANCE (< threshold) / DISCREPANCY

Think step by step. Show your work for each comparison.

Example:
- P&L (Doc 1) shows Revenue of $5,234,000 for FY2025
- Bank Statement (Doc 2) shows total deposits of $5,189,000 for same period
- Expected: Revenue >= Deposits (revenue includes non-cash items like AR)
- Delta: $45,000 (0.86%)
- Classification: MINOR_VARIANCE - consistent with AR growth
```

### 7.3 Self-Consistency for Discrepancy Validation

Generate multiple reasoning paths and check for agreement:

```
"Analyze whether the revenue figure is consistent across
 these three documents. Provide your analysis THREE times
 using different reasoning approaches:

 Approach 1: Top-down (start with the highest-level figure
              and trace down)
 Approach 2: Bottom-up (start with bank transactions and
              build up)
 Approach 3: Cross-check (compare each pair of documents
              independently)

 Then compare your three analyses. Where all three agree,
 report HIGH CONFIDENCE. Where they disagree, report the
 specific discrepancy and why the approaches diverged."
```

### 7.4 Structured Output for Entity Linking

```
For each financial line item in Document B, find the
best matching line item in Document A (the reference document).

Output as JSON:
{
  "matches": [
    {
      "doc_b_label": "Total Sales",
      "doc_b_amount": 5234000,
      "doc_a_label": "Revenue",
      "doc_a_amount": 5234000,
      "match_type": "exact_amount_synonym_label",
      "confidence": 0.95,
      "reasoning": "Same amount, 'Total Sales' is a common
                    synonym for 'Revenue' on income statements"
    },
    {
      "doc_b_label": "Payroll Expenses",
      "doc_b_amount": 1200000,
      "doc_a_label": "Salaries and Wages",
      "doc_a_amount": 980000,
      "match_type": "partial_overlap",
      "confidence": 0.60,
      "reasoning": "Payroll Expenses likely includes benefits
                    and taxes beyond base Salaries and Wages.
                    Delta of $220K (~18%) is plausible for
                    payroll burden."
    }
  ],
  "unmatched_b": [...],
  "unmatched_a": [...]
}
```

### 7.5 Curiosity-Driven Iterative Prompting

Inspired by CuriousLLM, apply an iterative deepening pattern:

```
Step 1: "What financial assertions can you verify from
         Document 1 alone?"

Step 2: "Given those assertions, what questions would you
         need answered by other documents to validate them?"

Step 3: [Retrieve relevant sections from other documents]

Step 4: "Given this new evidence, which assertions are
         confirmed, which are contradicted, and what new
         questions arise?"

Step 5: [Repeat steps 3-4 until no new questions arise
         or max iterations reached]
```

### 7.6 Schema-Guided Extraction

Provide the LLM with the target knowledge graph schema:

```
Extract entities and relationships from this financial
document according to this schema:

Entity types: ACCOUNT, AMOUNT, PERIOD, ADJUSTMENT
Relationship types:
  - (ACCOUNT)-[HAS_BALANCE]->(AMOUNT)
  - (AMOUNT)-[FOR_PERIOD]->(PERIOD)
  - (AMOUNT)-[ADJUSTED_BY]->(ADJUSTMENT)
  - (ACCOUNT)-[SUBTOTAL_OF]->(ACCOUNT)

For each entity, include:
  - A canonical label (standardized)
  - The exact text as it appears in the document
  - The location in the document (page, table, row)

For each relationship, include:
  - Source and target entity IDs
  - Confidence score (0-1)
  - Evidence text that supports this relationship
```

### 7.7 Anti-Patterns to Avoid

1. **Stuffing all documents into one prompt:** Even with 1M+ context windows, accuracy degrades significantly with more than 3-4 financial documents. Map-reduce outperforms stuffing.

2. **Asking for "all discrepancies" without structure:** Open-ended prompts produce hallucinated discrepancies. Always provide specific categories and thresholds.

3. **Trusting LLM arithmetic:** LLMs routinely make arithmetic errors on financial data. Extract numbers, compute differences programmatically, then ask the LLM to interpret the pre-computed deltas.

4. **Ignoring document structure:** Financial statements have hierarchical structure (headers, subtotals, totals). Flattening to plain text loses critical information about what sums to what.

---

## 8. Implications and Recommendations

### 8.1 What Works Today (Production-Ready)

- **Embedding-based candidate generation** for account name matching (with structured post-filtering)
- **Map-reduce prompting** for multi-document analysis
- **DataSnipper-style tie-outs** for audit workpaper automation
- **Vector RAG** for simple document QA
- **Schema-guided LLM extraction** for knowledge graph population (with human review)

### 8.2 What Works with Caveats (Early Production)

- **LazyGraphRAG** for cost-effective graph-based retrieval (integrated into Microsoft products, open-source integration pending)
- **LLM-based entity linking** when restricted to a small target taxonomy (100-300 concepts)
- **AI reconciliation** for structured transaction matching (85-90% automation rate)
- **Agentic multi-hop QA** (CuriousLLM pattern) for iterative evidence gathering

### 8.3 What Remains Research-Grade

- **Full cross-document entity resolution** for financial concepts at taxonomy scale (17% accuracy)
- **Automated proof of cash** from unstructured documents end-to-end
- **Financial CDCR benchmarks** (no public dataset exists)
- **Real-time knowledge graph maintenance** as documents trickle in
- **Cross-document discrepancy explanation** (finding is easier than explaining)

### 8.4 Architecture Recommendation for Financial Cross-Document Systems

Based on the state of the art, an effective architecture combines:

1. **Ingestion layer:** Document classification + table extraction + OCR (solved)
2. **Extraction layer:** LLM-based structured extraction with schema guidance (works at 70%+ for extraction, needs human review for linking)
3. **Knowledge graph layer:** Lightweight graph (LazyGraphRAG-style) with financial entity schema, built incrementally as documents arrive
4. **Reconciliation layer:** Deterministic rules for arithmetic validation + LLM for fuzzy matching and explanation
5. **Query layer:** Hybrid vector + graph retrieval, with curiosity-driven iterative deepening for complex questions
6. **Validation layer:** Self-consistency checks across multiple reasoning paths, with programmatic arithmetic verification

The critical insight from the research: **separate extraction (where LLMs excel) from validation (where deterministic rules excel)**. The systems that try to do both in a single LLM call produce the least reliable results.

---

## Sources

### Cross-Document Entity Resolution
- [Piecing Together Cross-Document Coreference Resolution Datasets (LREC 2026)](https://arxiv.org/abs/2603.00621)
- [xCoRe: Cross-context Coreference Resolution (EMNLP 2025)](https://aclanthology.org/2025.emnlp-main.1737/)
- [Cross-Document Contextual Coreference Resolution in Knowledge Graphs](https://arxiv.org/abs/2504.05767)
- [FinCaKG-Onto: Financial Causality KG and Domain Ontology (2025)](https://link.springer.com/article/10.1007/s10489-025-06247-1)
- [FIBO - Financial Industry Business Ontology](https://spec.edmcouncil.org/fibo/)
- [Standardizing XBRL Financial Reporting Tags with NLP (SSRN)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4613085)
- [Agentic Entity Resolution - Senzing](https://senzing.com/what-is-agentic-entity-resolution/)
- [Beyond the Hype: How Structured Data Can Save AI Financial Analysis (XBRL.org)](https://www.xbrl.org/beyond-the-hype-how-structured-data-can-save-ai-financial-analysis/)

### Discrepancy Detection
- [How AI Is Shaping Forensic Accounting Practices in 2025](https://www.turningnumbers.com/blog/how-ai-tools-are-shaping-forensic-accounting-practices-in-2025)
- [Valid8 Financial - Forensic Investigations](https://www.valid8financial.com/use-cases/forensic-investigations)
- [DataSnipper - Intelligent Audit Automation](https://www.datasnipper.com/)
- [Discrepancy AI](https://www.discrepancyai.com/)
- [AI Reconciliation: 8 Real-World Use Cases (Ledge)](https://www.ledge.co/content/ai-reconciliation)
- [AI-powered Financial Anomaly Detection (WJARR 2025)](https://journalwjarr.com/sites/default/files/fulltext_pdf/WJARR-2025-1461.pdf)

### Multi-Document QA
- [CuriousLLM: Multi-Document QA with KG Reasoning (NAACL 2025)](https://aclanthology.org/2025.naacl-industry.23/)
- [Hierarchical Curriculum Learning for Multi-Document Reasoning (2026)](https://www.preprints.org/manuscript/202603.0643)
- [Reasoning in Trees: Improving RAG (2026)](https://arxiv.org/pdf/2601.11255)
- [PRISM: Agentic Retrieval for Multi-Document QA](https://openreview.net/pdf/9f494ff1d6e1c58247676f45e0dea16789ddaff8.pdf)

### Knowledge Graph Construction
- [FinReflectKG: Agentic KG Construction (ICAIF 2025)](https://arxiv.org/abs/2508.17906)
- [Neo4j LLM Knowledge Graph Builder (2025)](https://neo4j.com/blog/developer/llm-knowledge-graph-builder-release/)
- [From LLMs to Knowledge Graphs: Production-Ready Graph Systems (2025)](https://medium.com/@claudiubranzan/from-llms-to-knowledge-graphs-building-production-ready-graph-systems-in-2025-2b4aff1ec99a)
- [GraphRAG & Knowledge Graphs: Making Data AI-Ready for 2026 (Fluree)](https://flur.ee/fluree-blog/graphrag-knowledge-graphs-making-your-data-ai-ready-for-2026/)
- [FinReflectKG Dataset (HuggingFace)](https://huggingface.co/datasets/domyn/FinReflectKG)

### LazyGraphRAG and Lightweight Approaches
- [LazyGraphRAG: Setting a New Standard (Microsoft Research)](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/)
- [GraphRAG vs LazyGraphRAG (DEV Community)](https://dev.to/pullreview/graphrag-vs-lazygraphrag-revolutionizing-retrieval-augmented-generation-fhi)
- [LightRAG: Simple and Fast Alternative to GraphRAG](https://www.analyticsvidhya.com/blog/2025/01/lightrag/)
- [GraphRAG vs HippoRAG vs PathRAG vs OG-RAG (2026)](https://medium.com/graph-praxis/graphrag-vs-hipporag-vs-pathrag-vs-og-rag-choosing-the-right-architecture-for-your-knowledge-graph-a4745e8b125f)
- [Graph RAG vs Vector RAG: Choosing the Right Architecture (2026)](https://medium.com/@ajaysrinivasan87/graph-rag-vs-vector-rag-choosing-the-right-architecture-for-enterprise-use-cases-f3f6205f959f)
- [Knowledge Graph vs Vector RAG: Benchmarking (Neo4j)](https://neo4j.com/blog/developer/knowledge-graph-vs-vector-rag/)

### Financial-Specific
- [Cash Reconciliation Guide (Numeric)](https://www.numeric.io/blog/cash-reconciliation-guide)
- [Top AI Audit Tools for CFOs 2026 (EverWorker)](https://everworker.ai/blog/ai_audit_tools_cfo_finance_assurance_2026)
- [Rillet vs Campfire Breakdown (Numeric)](https://www.numeric.io/blog/rillet-vs-campfire)
- [LLMs for Financial Document Analysis: SEC Filings (IntuitionLabs)](https://intuitionlabs.ai/articles/llm-financial-document-analysis)
- [On the Comprehensibility of Multi-structured Financial Documents using LLMs](https://arxiv.org/html/2506.05182)

### Prompt Engineering
- [Unleashing the Potential of Prompt Engineering for LLMs (Cell Patterns, 2025)](https://www.cell.com/patterns/fulltext/S2666-3899(25)00108-4)
- [Comprehensive Taxonomy of Prompt Engineering Techniques (2026)](https://jamesthez.github.io/files/liu-fcs26.pdf)
- [Long Document Summarization with Map-Reduce (Google Cloud)](https://cloud.google.com/blog/products/ai-machine-learning/long-document-summarization-with-workflows-and-gemini-models)
- [LLM x MapReduce: Simplified Long-Sequence Processing (ACL 2025)](https://aclanthology.org/2025.acl-long.1341.pdf)
