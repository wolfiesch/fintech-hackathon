# AI Agent Memory Architectures: State of the Art (Early 2026)

Research compiled April 2026 for fintech hackathon preparation.

---

## Table of Contents

1. [Mem0 and Production Memory Frameworks](#1-mem0-and-production-memory-frameworks)
2. [Graph Memory for Agents](#2-graph-memory-for-agents)
3. [Memory Taxonomy: Episodic vs Semantic vs Procedural](#3-memory-taxonomy-episodic-vs-semantic-vs-procedural)
4. [Structured Context Management](#4-structured-context-management)
5. [Key Papers and Implementations (2025-2026)](#5-key-papers-and-implementations-2025-2026)
6. [Practical Implementation Patterns for a Hackathon](#6-practical-implementation-patterns-for-a-hackathon)

---

## 1. Mem0 and Production Memory Frameworks

### 1.1 Mem0: The Leading Open-Source Memory Layer

[Mem0](https://github.com/mem0ai/mem0) is the most widely adopted open-source agent memory system as of early 2026. Its architecture was formalized in the paper ["Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory"](https://arxiv.org/abs/2504.19413) (April 2025).

**Core architecture - two-phase pipeline:**

**Phase 1: Extraction.** The system ingests three context sources: (1) the latest user-agent exchange, (2) a rolling summary of the conversation, and (3) the `m` most recent messages. An LLM extracts a concise set of candidate memories (atomic facts). A background module refreshes the long-term summary asynchronously so inference never stalls.

**Phase 2: Update (Consolidation).** Each new candidate memory is compared against the top `s` most similar entries in the vector database. The LLM then chooses one of four operations:

| Operation | When Used |
|-----------|-----------|
| **ADD** | New fact, no existing similar memory |
| **UPDATE** | Similar memory exists but new version has higher information content |
| **DELETE** | New fact contradicts an existing memory |
| **NOOP** | Existing memory already captures this information |

This consolidation loop is what makes Mem0 different from naive RAG - it actively maintains a clean, non-redundant memory store rather than just appending embeddings.

**Performance numbers (from the paper):**
- 26% relative improvement in LLM-as-a-Judge metric over OpenAI's memory
- 91% lower p95 latency compared to full-context approaches
- 90%+ token cost savings vs. stuffing the full conversation into context

**Code pattern (minimal Mem0 integration):**

```python
from mem0 import Memory

m = Memory()

# Add memories from a conversation
m.add("I work at SynthGL and we process financial statements",
      user_id="user_123")

# Later, retrieve relevant memories for a new query
results = m.search("What company does the user work at?",
                   user_id="user_123")
# Returns: [{"memory": "Works at SynthGL, processes financial statements", ...}]
```

### 1.2 Mem0g: Graph-Enhanced Memory

Mem0g extends the base architecture by storing memories as a **directed labeled graph** where entities are nodes and relationships are edges. The extraction phase adds an Entity Extractor and Relations Generator. The update phase adds a Conflict Detector that flags overlapping or contradictory nodes/edges, and an LLM-powered Update Resolver decides whether to add, merge, invalidate, or skip graph elements.

This matters for financial document understanding because entity relationships (Company X acquired Company Y, Person Z is CFO of Company W) are first-class citizens in the memory structure.

### 1.3 What Shipped in 2025-2026

Production memory infrastructure expanded significantly:

- **Apache Cassandra support** (v1.0.1, November 2025) - for high-throughput distributed storage
- **Valkey support** (v0.1.118, September 2025) - Redis-compatible, for teams needing fast in-memory access
- **Group-Chat v2 with Actor-Aware Memories** (June 2025) - tags each memory with its source actor, enabling multi-agent systems where a planning agent can filter for what the *user* said vs. what another agent inferred
- **OpenMemory Cloud** (June 2025) - hosted variant with managed infrastructure
- **21 framework integrations, 19 vector store backends, 3 hosting models** as of early 2026

### 1.4 Letta (formerly MemGPT): The OS Paradigm

[Letta](https://github.com/letta-ai/letta) introduced the **LLM-as-Operating-System** paradigm from the [MemGPT paper](https://arxiv.org/abs/2310.08560) (October 2023, UC Berkeley). The core idea: treat LLM context as RAM and external storage as disk, with the agent managing its own memory hierarchy through self-directed tool calls.

**Memory tiers:**

| Tier | Analogy | Description |
|------|---------|-------------|
| **Core memory** | RAM | Always in context. Editable by the agent. Contains system persona + user profile. |
| **Conversational memory** | Page file | Recent conversation history, paged in/out as needed |
| **Archival memory** | Disk | Unlimited vector-indexed storage for long-term facts |
| **External files** | External drives | Uploaded documents, databases |

The agent calls tools like `core_memory_append`, `core_memory_replace`, `archival_memory_insert`, and `archival_memory_search` to actively manage what lives where. This is the key innovation: the LLM decides what to remember, what to forget, and what to page in.

**Production status (2025-2026):** Letta now provides database backends, persistence, state management, an Agent Development Environment (ADE), SDKs, and monitoring. The Letta v1 agent loop was rearchitected drawing lessons from ReAct, MemGPT, and Claude Code patterns.

### 1.5 Other Production Memory Frameworks

| Framework | Memory Approach | Best For |
|-----------|----------------|----------|
| **[LangGraph](https://docs.langchain.com/oss/python/langgraph/memory)** | Checkpointers (short-term, thread-scoped) + Store API (long-term, namespace-scoped JSON documents). MongoDB, SQLite, Postgres backends. | Teams already in the LangChain ecosystem |
| **[CrewAI](https://docs.crewai.com/en/concepts/memory)** | Unified Memory class with adaptive-depth recall (blends semantic similarity, recency, importance). ChromaDB for short-term, SQLite for task results. | Multi-agent role-based systems |
| **OpenAI Assistants** | Thread-based conversation history (automatic). Long-term recall is left to external retrieval. | Simple chatbot use cases |
| **[A-MEM](https://arxiv.org/abs/2502.12110)** | Zettelkasten-inspired interconnected notes with auto-generated keywords, tags, and cross-links. NeurIPS 2025. | Research-grade memory with self-organizing structure |

---

## 2. Graph Memory for Agents

Graph memory moved from experimental to production between 2024 and early 2026. The key insight: vector similarity alone cannot capture entity relationships, temporal evolution, or multi-hop reasoning.

### 2.1 Graphiti / Zep: Temporal Knowledge Graphs

[Graphiti](https://github.com/getzep/graphiti) (open source, by Zep) is the most production-ready temporal knowledge graph engine for agents. The [paper](https://arxiv.org/abs/2501.13956) was published January 2025.

**Architecture - three subgraph layers:**

| Subgraph | Purpose | Analogy |
|----------|---------|---------|
| **Episodic** | Raw conversation episodes with timestamps | "What happened" |
| **Semantic** | Extracted entities and relationships | "What we know" |
| **Community** | High-level domain summaries (auto-generated via Leiden algorithm) | "The big picture" |

**Temporal fact management** is the killer feature. Facts have validity windows. When information changes, old facts are invalidated - not deleted. You can query "what is true now" or "what was true at any point in time." This is directly relevant to financial document understanding where numbers change across reporting periods.

**How updates work:**
1. New information arrives (conversation turn, document chunk, API response)
2. Graphiti uses hybrid search (semantic embeddings + BM25 keyword + graph traversal) to find related existing knowledge
3. A conflict detector identifies contradictions with existing facts
4. Temporal metadata determines which version is current
5. Old facts are invalidated (not deleted), preserving history

**Performance:** 94.8% accuracy on the Deep Memory Retrieval (DMR) benchmark (vs. MemGPT's 93.4%). P95 retrieval latency of 300ms. Critically, **no LLM calls during retrieval** - it uses only embeddings, BM25, and graph traversal at read time.

**Code pattern:**

```python
from graphiti_core import Graphiti
from graphiti_core.nodes import EpisodeType

graph = Graphiti("bolt://localhost:7687", "neo4j", "password")

# Add episodes (conversations, documents, events)
await graph.add_episode(
    name="Q3 Financial Review",
    episode_body="Revenue was $4.2M in Q3, up from $3.8M in Q2...",
    source=EpisodeType.text,
    reference_time=datetime(2025, 10, 15),
)

# Search with temporal awareness
results = await graph.search("What was the most recent revenue figure?")
# Returns entities + relationships + temporal validity
```

### 2.2 Neo4j's Agent Memory Stack

Neo4j invested $100M+ in agentic AI infrastructure during 2025. Key components:

- **[neo4j-labs/agent-memory](https://github.com/neo4j-labs/agent-memory)**: Graph-native memory system implementing the POLE+O model (Person, Object, Location, Event + Organization). Three memory types: short-term (conversation), long-term (entity knowledge graph), and reasoning memory (decision traces with provenance).
- **[create-context-graph](https://github.com/neo4j-labs/create-context-graph)**: Scaffold AI agents with graph-based reasoning memory in seconds.
- **Neo4j Aura Agent** (early access): Build, test, deploy agents grounded on enterprise data.
- **Neo4j MCP server**: Natural language querying, auto-generated graph models, memory persistence.

### 2.3 Kuzu: Embedded Graph for Lightweight Agents

[Kuzu](https://github.com/kuzudb/kuzu) is the DuckDB of graph databases - embedded, in-process, C++, zero network overhead. For hackathon-scale projects, it eliminates the need for a Neo4j server.

**Key stats:**
- Sub-3ms memory recall, sub-8ms memory generation
- Works completely offline (no LLM calls for retrieval)
- Database is just a folder you can git-track

**Caveat:** The original KuzuDB team archived the project in October 2025. An active fork is maintained by [Vela Partners](https://www.vela.partners/blog/kuzudb-ai-agent-memory-graph-database) with concurrent write support for multi-agent systems.

**[kuzu-memory](https://pypi.org/project/kuzu-memory/)** is a pip-installable wrapper providing MCP server support for Claude and other AI tools.

### 2.4 When to Use Graph Memory vs. Vector Memory

| Scenario | Vector (Mem0 / RAG) | Graph (Graphiti / Neo4j) |
|----------|---------------------|--------------------------|
| "What did the user say about X?" | Good | Good |
| "How are Company A and Company B related?" | Poor | Excellent |
| "What changed between Q2 and Q3 reports?" | Poor | Excellent (temporal) |
| "Find all entities connected to this transaction" | Poor | Excellent (traversal) |
| "What's similar to this financial statement?" | Excellent | Adequate |
| Setup complexity | Low (pip install) | Medium (Neo4j) to Low (Kuzu) |
| Latency | ~50-200ms | ~100-300ms |

For a financial document understanding agent, **graph memory is the stronger choice** because entity relationships and temporal changes are core to the domain.

---

## 3. Memory Taxonomy: Episodic vs Semantic vs Procedural

### 3.1 The Three Memory Types

The cognitive science taxonomy maps directly to agent systems, as formalized in several 2025 surveys:

**Episodic Memory** - "What happened"
- Stores specific experiences with temporal and contextual details
- In agents: raw conversation turns, document processing events, tool call results
- Analogous to hippocampal memory in neuroscience
- Example: "On March 15, the user uploaded a Q3 income statement and asked about revenue trends"

**Semantic Memory** - "What we know"
- Stores general facts and knowledge abstracted from specific episodes
- In agents: extracted entities, relationships, user preferences, domain knowledge
- Analogous to neocortical memory
- Example: "Company X had Q3 revenue of $4.2M" (extracted from the episode above)

**Procedural Memory** - "How to do things"
- Stores learned skills, routines, and action patterns
- In agents: prompt templates, tool usage patterns, workflow sequences
- The least mature of the three in current agent systems
- Example: "When processing an income statement, first identify the reporting period, then extract line items top-to-bottom"

### 3.2 Recent Taxonomy Papers

**["Memory in the Age of AI Agents: A Survey"](https://arxiv.org/abs/2512.13564)** (December 2025, 47 authors) - The definitive survey. Proposes a finer-grained taxonomy from three perspectives:

- **Form**: Token-level memory (in-context), parametric memory (fine-tuned weights), latent memory (hidden states)
- **Function**: Factual memory, experiential memory, working memory
- **Dynamics**: How memory is formed, evolved, and retrieved over time

**["Anatomy of Agentic Memory"](https://arxiv.org/html/2602.19320v1)** (February 2026) - Empirical analysis of memory system limitations. Organizes Memory-Augmented Generation into four structures: Lightweight Semantic, Entity-Centric/Personalized, Episodic/Reflective, and Structured/Hierarchical.

**["Mem^p: Exploring Agent Procedural Memory"](https://arxiv.org/html/2508.06433v2)** (2025) - Focuses specifically on procedural memory, noting that contemporary agents store procedural knowledge either as brittle prompt templates or implicitly in model parameters that are expensive to update. Proposes explicit procedural memory extraction.

**["AI Meets Brain: A Unified Survey"](https://arxiv.org/html/2512.23343v1)** (December 2025) - Bridges cognitive neuroscience and autonomous agents. Key insight: in real life, episodic and semantic memory are intertwined - repeatedly experiencing similar events allows extraction of stable structures (episodic-to-semantic transformation). This is exactly what an accumulating document understanding system should do.

### 3.3 Which Memory Types Matter for Document Understanding?

For a financial document understanding agent:

| Memory Type | Relevance | Example |
|-------------|-----------|---------|
| **Semantic** | **Critical** | Extracted entities (companies, accounts, amounts), relationships (subsidiary-of, reported-by), FSLI mappings |
| **Episodic** | **High** | Which documents were processed, what the user asked, what corrections were made |
| **Procedural** | **Medium** | Learned patterns for parsing specific document formats, common classification rules |

The episodic-to-semantic transformation is especially relevant: as you process multiple financial statements from the same company, individual document processing events (episodic) should consolidate into a structured understanding of the company's financial profile (semantic).

---

## 4. Structured Context Management

### 4.1 The Context Rot Problem

[Chroma's "Context Rot" research](https://research.trychroma.com/context-rot) (2025) tested 18 frontier models and found that **every single one** exhibits performance degradation as input length increases. Key findings:

- A model with a 200K token window can show significant degradation at 50K tokens
- The decline is continuous, not a cliff
- Three compounding mechanisms: (1) lost-in-the-middle effect (30%+ accuracy drops in middle sections), (2) attention dilution (quadratic complexity - 100K tokens means 10 billion pairwise attention computations), (3) distractor interference (semantically similar but irrelevant content actively misleads)

**Implication for document understanding:** You cannot solve accumulating knowledge by just stuffing more context. You need structured memory external to the context window.

### 4.2 Structured Context Techniques

**Minimum Viable Context (MVC):** Include only the smallest set of inputs the model needs for the current step. Clear instructions, the specific user request, targeted examples, minimal enabled tools, and core facts. Leave everything else in external memory.

**Append-Only Context with Stable Prefixes (from [Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)):** The KV-cache hit rate is the single most important metric for production agents. Cached tokens cost 10x less than uncached (e.g., $0.30/MTok cached vs. $3.00/MTok uncached on Claude Sonnet). Rules:
- Keep your system prompt prefix stable across turns
- Make context append-only (never modify previous turns)
- Use deterministic serialization

**Tool Masking via State Machine:** Instead of adding/removing tools from context (which invalidates KV-cache), use a context-aware state machine that masks token logits during decoding to prevent/enforce certain actions based on current state.

**File System as Extended Memory (Manus pattern):** Teach the agent to use file operations as externalized memory. The file system is structured, unlimited in size, and persistent. Rather than aggressive context compression that risks information loss, write intermediate results to files and read them back when needed.

### 4.3 Managing a Growing Entity/Relationship Schema

For an agent that accumulates understanding across multiple documents, a practical pattern is maintaining a structured JSON state object:

```python
from pydantic import BaseModel
from typing import Optional

class Entity(BaseModel):
    id: str
    name: str
    type: str  # "company", "person", "account", "amount"
    attributes: dict
    first_seen: str  # document reference
    last_updated: str

class Relationship(BaseModel):
    source_id: str
    target_id: str
    relation: str  # "subsidiary_of", "reported_by", "line_item_of"
    confidence: float
    temporal_validity: Optional[str]  # "Q3 2025", "FY 2024"

class DocumentUnderstanding(BaseModel):
    entities: list[Entity]
    relationships: list[Relationship]
    processing_log: list[str]  # episodic: what was processed and when
    summary: str  # rolling natural-language summary
```

**Managing growth without exceeding token limits:**

1. **Tiered inclusion**: Always include the summary and high-confidence entities. Include relationships only when relevant to the current query. Include processing log only when the user asks about provenance.
2. **Compression triggers**: When the entity list exceeds a threshold (e.g., 100 entities), trigger a consolidation step that merges duplicates and drops low-confidence entries.
3. **Selective retrieval**: Use the current query to retrieve only relevant entities from the full store (vector search over entity descriptions).
4. **Offload to files**: Write the full state to a JSON file. Include only a summary + the most relevant slice in context.

### 4.4 JetBrains' Context Management Research

[JetBrains Research (December 2025)](https://blog.jetbrains.com/research/2025/12/efficient-context-management/) identified two primary approaches:

- **Observation masking**: Hide older, less important information from the agent
- **LLM summarization**: Generate compressed summaries of older context

Their results showed sublinear context growth: **<7K tokens after 100 turns** vs. >91K for naive ReAct, while preserving 98-99% survival probability of key details.

**Practical threshold**: When session context crosses 85% of the model's window, truncate older tool calls with pointers to disk. When that's insufficient, fall back to summarization.

### 4.5 The ACE Framework

[Agentic Context Engineering (ACE)](https://arxiv.org/abs/2510.04618) treats contexts as evolving playbooks that accumulate, refine, and organize strategies through a modular process of generation, reflection, and curation. ACE prevents knowledge collapse with structured, incremental updates - directly relevant to an agent that must accumulate understanding across documents without losing earlier insights.

---

## 5. Key Papers and Implementations (2025-2026)

### 5.1 Must-Read Papers

| Paper | Date | Key Contribution | Link |
|-------|------|-------------------|------|
| **"Memory in the Age of AI Agents: A Survey"** | Dec 2025 | Definitive survey. Token/parametric/latent forms, factual/experiential/working functions. | [arxiv.org/abs/2512.13564](https://arxiv.org/abs/2512.13564) |
| **"Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory"** | Apr 2025 | Production memory architecture with extraction/update pipeline | [arxiv.org/abs/2504.19413](https://arxiv.org/abs/2504.19413) |
| **"Zep: A Temporal Knowledge Graph Architecture for Agent Memory"** | Jan 2025 | Temporal KG with episodic/semantic/community subgraphs | [arxiv.org/abs/2501.13956](https://arxiv.org/abs/2501.13956) |
| **"A-MEM: Agentic Memory for LLM Agents"** | Feb 2025 (NeurIPS 2025) | Zettelkasten-inspired self-organizing memory | [arxiv.org/abs/2502.12110](https://arxiv.org/abs/2502.12110) |
| **"MemGPT: Towards LLMs as Operating Systems"** | Oct 2023 | Foundational OS-inspired memory hierarchy | [arxiv.org/abs/2310.08560](https://arxiv.org/abs/2310.08560) |
| **"Anatomy of Agentic Memory"** | Feb 2026 | Taxonomy + empirical analysis of memory evaluation limitations | [arxiv.org/html/2602.19320v1](https://arxiv.org/html/2602.19320v1) |
| **"Mem^p: Exploring Agent Procedural Memory"** | 2025 | First focused treatment of procedural memory for agents | [arxiv.org/html/2508.06433v2](https://arxiv.org/html/2508.06433v2) |
| **"AI Meets Brain: A Unified Survey"** | Dec 2025 | Bridges cognitive neuroscience and agent memory | [arxiv.org/html/2512.23343v1](https://arxiv.org/html/2512.23343v1) |
| **"Agentic Context Engineering"** (ACE) | Oct 2025 | Self-improving context as evolving playbooks | [arxiv.org/abs/2510.04618](https://arxiv.org/abs/2510.04618) |
| **"Context Rot"** (Chroma) | 2025 | Systematic proof that all models degrade with more context | [research.trychroma.com/context-rot](https://research.trychroma.com/context-rot) |
| **"From Human Memory to AI Memory"** | Apr 2025 | Survey bridging human memory mechanisms to LLM memory | [arxiv.org/html/2504.15965v1](https://arxiv.org/html/2504.15965v1) |

### 5.2 Paper Reading List (curated)

The [Agent-Memory-Paper-List](https://github.com/Shichun-Liu/Agent-Memory-Paper-List) GitHub repository maintains a comprehensive, regularly-updated list associated with the "Memory in the Age of AI Agents" survey.

Recent additions (January 2026):
- **MemRL**: Self-Evolving Agents via Runtime Reinforcement Learning on Episodic Memory
- **EverMemOS**: A Self-Organizing Memory Operating System for Structured Long-Horizon Reasoning

The [ICLR 2026 Workshop "MemAgents"](https://openreview.net/pdf?id=U51WxL382H) focuses specifically on memory for LLM-based agentic systems.

### 5.3 Open-Source Implementations

| Project | Stars (approx.) | Language | Key Feature | Link |
|---------|-----------------|----------|-------------|------|
| **mem0** | 25K+ | Python | Production memory with extraction/update/graph | [github.com/mem0ai/mem0](https://github.com/mem0ai/mem0) |
| **letta** | 15K+ | Python | Stateful agents with OS-style memory management | [github.com/letta-ai/letta](https://github.com/letta-ai/letta) |
| **graphiti** | 5K+ | Python | Temporal knowledge graphs, Zep's open-source engine | [github.com/getzep/graphiti](https://github.com/getzep/graphiti) |
| **A-MEM** | 2K+ | Python | Zettelkasten-style self-organizing memory | [github.com/agiresearch/A-mem](https://github.com/agiresearch/A-mem) |
| **neo4j agent-memory** | New | Python | POLE+O graph memory with reasoning traces | [github.com/neo4j-labs/agent-memory](https://github.com/neo4j-labs/agent-memory) |
| **kuzu-memory** | - | Python | Embedded graph memory, <3ms recall, MCP support | [github.com/bobmatnyc/kuzu-memory](https://github.com/bobmatnyc/kuzu-memory) |
| **LangGraph** | Part of LangChain | Python/TS | Checkpointer + Store API for stateful graphs | [docs.langchain.com](https://docs.langchain.com/oss/python/langgraph/memory) |

### 5.4 Industry Blog Posts Worth Reading

- [State of AI Agent Memory 2026](https://mem0.ai/blog/state-of-ai-agent-memory-2026) - Mem0's annual landscape review
- [Context Engineering for AI Agents: Lessons from Building Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) - Practical production lessons
- [Context Management for Deep Agents](https://blog.langchain.com/context-management-for-deepagents/) - LangChain's perspective
- [Cutting Through the Noise: Smarter Context Management](https://blog.jetbrains.com/research/2025/12/efficient-context-management/) - JetBrains research
- [Benchmarking AI Agent Memory: Is a Filesystem All You Need?](https://www.letta.com/blog/benchmarking-ai-agent-memory) - Letta's benchmark analysis
- [State of Context Engineering in 2026](https://www.newsletter.swirlai.com/p/state-of-context-engineering-in-2026) - Aurimas Griciuinas' overview

---

## 6. Practical Implementation Patterns for a Hackathon

### 6.1 Decision Framework: What to Build in 7 Hours

For a 7-hour hackathon focused on "accumulating document understanding," the implementation choice depends on your ambition level:

| Tier | Approach | Setup Time | What You Get |
|------|----------|-----------|--------------|
| **Quick (recommended)** | Mem0 + structured Pydantic state | 30 min | Working memory that persists across documents, entity extraction, dedup |
| **Medium** | LangGraph + Mem0 + file-based state | 1-2 hours | Stateful workflow graph with long-term memory and checkpointing |
| **Ambitious** | Graphiti + Neo4j (or Kuzu) | 2-3 hours | Temporal knowledge graph with entity relationships and time-aware queries |

### 6.2 Recommended Hackathon Pattern: Accumulating Document Understanding

The simplest architecture that captures the core value:

```
Document 1 ──> Extract entities/facts ──> Update memory store
Document 2 ──> Extract entities/facts ──> Update memory store (with dedup)
Document 3 ──> Extract entities/facts ──> Update memory store (with dedup)
                                              │
User Query ──────────────────────────> Retrieve relevant memories ──> LLM answers
```

**Implementation using Mem0 (fastest path):**

```python
import json
from mem0 import Memory
from openai import OpenAI

# Initialize
client = OpenAI()
memory = Memory()
SESSION_ID = "hackathon-demo"

def process_document(doc_text: str, doc_name: str):
    """Extract understanding from a document and store in memory."""
    # Step 1: Extract structured facts using LLM
    extraction_prompt = f"""
    Extract key financial facts from this document.
    Return a JSON array of facts, each with:
    - "fact": the statement
    - "entities": list of entity names mentioned
    - "type": "financial_metric" | "relationship" | "event" | "metadata"

    Document ({doc_name}):
    {doc_text[:8000]}
    """

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": extraction_prompt}],
        response_format={"type": "json_object"}
    )

    facts = json.loads(response.choices[0].message.content)

    # Step 2: Store each fact in Mem0 (it handles dedup/update automatically)
    for fact in facts.get("facts", []):
        memory.add(
            f"[{doc_name}] {fact['fact']}",
            user_id=SESSION_ID,
            metadata={"source": doc_name, "type": fact.get("type", "unknown")}
        )

    return facts

def ask_question(question: str):
    """Answer a question using accumulated document understanding."""
    # Retrieve relevant memories
    relevant = memory.search(question, user_id=SESSION_ID, limit=20)

    context = "\n".join([f"- {m['memory']}" for m in relevant])

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": f"""You are a financial analyst assistant.
Answer based on the following accumulated knowledge from processed documents:

{context}

If the information is insufficient, say so."""},
            {"role": "user", "content": question}
        ]
    )

    return response.choices[0].message.content

# Usage
process_document(open("q3_income_statement.txt").read(), "Q3 2025 Income Statement")
process_document(open("q2_income_statement.txt").read(), "Q2 2025 Income Statement")
process_document(open("balance_sheet.txt").read(), "Q3 2025 Balance Sheet")

answer = ask_question("How did revenue change from Q2 to Q3?")
```

### 6.3 More Ambitious: Graph-Based Document Understanding with Graphiti

```python
import asyncio
from datetime import datetime
from graphiti_core import Graphiti
from graphiti_core.nodes import EpisodeType

async def main():
    # Connect to Neo4j (docker run -p 7687:7687 neo4j)
    graph = Graphiti("bolt://localhost:7687", "neo4j", "password")
    await graph.build_indices_and_constraints()

    # Process documents as episodes with temporal context
    documents = [
        ("Q2 2025 Income Statement", "Revenue: $3.8M, COGS: $2.1M...",
         datetime(2025, 6, 30)),
        ("Q3 2025 Income Statement", "Revenue: $4.2M, COGS: $2.3M...",
         datetime(2025, 9, 30)),
    ]

    for name, content, ref_time in documents:
        await graph.add_episode(
            name=name,
            episode_body=content,
            source=EpisodeType.text,
            reference_time=ref_time,
        )

    # Query with temporal awareness
    results = await graph.search("What was the revenue trend?")
    for result in results:
        print(f"Entity: {result.name}, Fact: {result.fact}")

    # Graph traversal for relationships
    results = await graph.search(
        "Which entities are connected to revenue?"
    )

asyncio.run(main())
```

### 6.4 Lightest-Weight Pattern: Pydantic State + JSON File

If you want zero external dependencies (no vector DB, no graph DB), use a structured state object with LLM-driven updates:

```python
import json
from pydantic import BaseModel, Field
from openai import OpenAI

class AccumulatedUnderstanding(BaseModel):
    """Growing structured understanding across documents."""
    entities: dict = Field(default_factory=dict,
        description="entity_name -> {type, attributes, sources}")
    relationships: list[dict] = Field(default_factory=list)
    key_metrics: dict = Field(default_factory=dict,
        description="metric_name -> {value, period, source}")
    documents_processed: list[str] = Field(default_factory=list)
    summary: str = ""

    def to_context(self, max_tokens: int = 4000) -> str:
        """Render as context string, respecting token budget."""
        # Always include summary
        parts = [f"Summary: {self.summary}"]

        # Include key metrics (high signal density)
        if self.key_metrics:
            parts.append("Key Metrics:")
            for name, info in self.key_metrics.items():
                parts.append(f"  - {name}: {info['value']} ({info['period']})")

        # Include entities if space allows
        if self.entities:
            parts.append(f"Known Entities ({len(self.entities)}):")
            for name, info in list(self.entities.items())[:20]:
                parts.append(f"  - {name} ({info['type']})")

        # Include relationships if space allows
        if self.relationships:
            parts.append(f"Relationships ({len(self.relationships)}):")
            for rel in self.relationships[:10]:
                parts.append(
                    f"  - {rel['source']} -> {rel['relation']} -> {rel['target']}")

        return "\n".join(parts)

    def save(self, path: str = "understanding.json"):
        with open(path, "w") as f:
            f.write(self.model_dump_json(indent=2))

    @classmethod
    def load(cls, path: str = "understanding.json"):
        with open(path) as f:
            return cls.model_validate_json(f.read())

client = OpenAI()
state = AccumulatedUnderstanding()

def process_and_update(doc_text: str, doc_name: str):
    """Process a document and update accumulated understanding."""
    current_context = state.to_context()

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": f"""You are updating a structured 
knowledge base from financial documents. 

Current understanding:
{current_context}

Given the new document below, output a JSON object with:
- "new_entities": [{{"name": str, "type": str, "attributes": dict}}]
- "new_relationships": [{{"source": str, "relation": str, "target": str}}]
- "new_metrics": [{{"name": str, "value": str, "period": str}}]
- "updated_summary": str (incorporate new info into existing summary)

Deduplicate against existing entities. Update metrics if newer data."""},
            {"role": "user", "content": f"Document: {doc_name}\n\n{doc_text[:6000]}"}
        ],
        response_format={"type": "json_object"}
    )

    updates = json.loads(response.choices[0].message.content)

    # Apply updates
    for entity in updates.get("new_entities", []):
        state.entities[entity["name"]] = {
            "type": entity["type"],
            "attributes": entity.get("attributes", {}),
            "sources": [doc_name]
        }

    state.relationships.extend(updates.get("new_relationships", []))

    for metric in updates.get("new_metrics", []):
        state.key_metrics[metric["name"]] = {
            "value": metric["value"],
            "period": metric["period"],
            "source": doc_name
        }

    state.summary = updates.get("updated_summary", state.summary)
    state.documents_processed.append(doc_name)
    state.save()

    return updates
```

### 6.5 Architecture Decision Guide

```
Is your hackathon project about...

Multi-document understanding?
├── Do you need entity relationships? (Company X owns Company Y)
│   ├── YES: Use Graphiti + Neo4j (or Kuzu for zero-infra)
│   └── NO: Use Mem0 (handles dedup, retrieval, persistence)
│
├── Do you need temporal tracking? (Q2 vs Q3 numbers)
│   ├── YES: Use Graphiti (built-in temporal fact management)
│   └── NO: Mem0 or Pydantic state is sufficient
│
└── Do you need to ship in < 3 hours?
    ├── YES: Pydantic state + JSON file (zero dependencies)
    └── NO: Mem0 (pip install mem0ai, ~30 min setup)

Single long conversation with memory?
├── Use Mem0 (designed for this exact case)
└── Or LangGraph checkpointer if already using LangChain

Multi-agent system?
├── Use LangGraph + Store API for cross-agent memory
└── Or Mem0 with user_id per agent for isolation
```

### 6.6 Key Pitfalls to Avoid

1. **Do not stuff everything into context.** Context rot is real and measurable. Every model degrades with more tokens. Use external memory.

2. **Do not skip deduplication.** Processing 10 documents about the same company will create 10 copies of the same facts. Mem0 handles this automatically; if rolling your own, you must implement it.

3. **Do not ignore temporal ordering.** Financial documents are inherently temporal. Q3 numbers supersede Q2 numbers for the same metric. Your memory system must track this.

4. **Do not use raw conversation history as memory.** Conversation history grows linearly and contains enormous amounts of noise (tool calls, thinking, intermediate results). Extract structured facts and store those instead.

5. **Cache-awareness matters even in a hackathon.** If using Claude or GPT-4, keep your system prompt stable across API calls. A single token change in the prefix invalidates the entire KV-cache and increases cost 10x.

---

## Summary: The State of Play

The agent memory landscape in early 2026 has matured from research curiosity to production infrastructure:

- **Mem0** is the default starting point for agent memory, with a clean extraction/update pipeline and graph extensions
- **Graphiti/Zep** leads for temporal knowledge graphs, with no-LLM-at-read-time retrieval
- **Letta** provides the most complete "agent OS" with self-managed memory hierarchies
- **Context engineering** (Manus, JetBrains, ACE) provides the discipline for keeping context efficient
- **Context rot** research proves that bigger windows are not a substitute for structured memory
- **Graph memory** has crossed from experimental to production, with 21 framework integrations

For a financial document understanding agent, the winning architecture combines: (1) a structured Pydantic state for the current session's accumulated understanding, (2) Mem0 or Graphiti for persistent cross-session memory, and (3) disciplined context management that includes only what's needed for each LLM call.

---

*Compiled from web research, April 2026. All arxiv links and GitHub repositories verified at time of writing.*
