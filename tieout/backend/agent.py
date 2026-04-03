"""
TieOut Agent - cross-document financial intelligence powered by Claude.

The agent processes documents one at a time, extracting entities and
cross-referencing them against everything it has seen before. When numbers
from different documents don't tie out, it flags discrepancies with
severity ratings and explanations.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

import anthropic

from .cached_responses import CACHED_RESPONSES
from .memory import (
    CrossReference,
    EngagementMemory,
    Finding,
)

logger = logging.getLogger(__name__)

MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = """\
You are TieOut, a financial due diligence agent specialized in cross-document analysis.

Your job: as documents arrive one by one, extract financial entities, cross-reference \
them against everything you've seen before, and flag discrepancies where numbers from \
different documents don't tie out.

You think like a senior QoE associate - you know that:
- Revenue on the P&L should roughly match cash deposits in bank statements (timing differences are normal, but large gaps signal risk)
- Retained earnings movement on the balance sheet should match net income from the P&L
- AP on the balance sheet should match the total of the AP aging report
- Concentrations in aging buckets (especially 90+ days) indicate liquidity stress
- Any gap >5% between corroborating sources warrants investigation

Be specific with numbers. Always state the exact amounts and the exact gap.
"""

ANALYSIS_PROMPT = """\
You are analyzing a document for the engagement on {company} ({period}).

## Your Current Memory
{memory}

## New Document: {doc_name}
{doc_content}

## Instructions

1. Extract ALL financial entities (accounts, line items, totals) with their exact dollar amounts.
2. Compare every extracted entity against your existing memory from prior documents.
3. Flag discrepancies where numbers from different documents don't tie.
4. Identify cross-references (links between entities that should agree).
5. Note any risk indicators (aging concentrations, unusual patterns).

Respond with this exact JSON structure:
{{
  "document_type": "income_statement | balance_sheet | bank_statement | ap_aging | other",
  "company_name": "extracted or inferred company name",
  "period": "extracted or inferred period",
  "extracted_entities": {{
    "entity_key": {{
      "label": "Human-readable label",
      "value": 1234567.00,
      "context": "Where in the document this came from"
    }}
  }},
  "cross_references": [
    {{
      "from_entity": "entity_key from this document",
      "from_document": "{doc_name}",
      "to_entity": "entity_key from a prior document",
      "to_document": "prior document name",
      "status": "consistent | discrepancy",
      "delta": 0.00,
      "explanation": "Why these should tie and what the gap means"
    }}
  ],
  "findings": [
    {{
      "type": "discrepancy | observation | risk",
      "severity": "high | medium | low",
      "title": "Short title",
      "description": "Detailed explanation with exact numbers",
      "documents": ["list of relevant document names"],
      "entities": ["list of entity keys involved"],
      "amount": 400000.00
    }}
  ],
  "narrative": "2-3 sentence human-readable summary of what you found. Be direct and specific."
}}

IMPORTANT: Only output valid JSON. No markdown, no code fences, no explanation outside the JSON.
"""


class TieOutAgent:
    """
    Cross-document financial intelligence agent.

    Processes documents sequentially, building up an engagement memory
    and flagging discrepancies that span multiple files.
    """

    def __init__(self, memory: EngagementMemory | None = None) -> None:
        self.use_cache = os.environ.get("TIEOUT_USE_CACHE", "").lower() in ("1", "true", "yes")
        try:
            self.client = anthropic.Anthropic()
        except anthropic.AuthenticationError:
            logger.warning("No valid Anthropic API key - falling back to cached mode")
            self.client = None
            self.use_cache = True
        self.memory = memory or EngagementMemory()

    async def process_document(
        self, doc_name: str, doc_content: str, raw_values: dict[str, float] | None = None
    ) -> dict[str, Any]:
        """
        Process a single document through the agent.

        Args:
            doc_name: Human-readable document name (e.g., "Income Statement")
            doc_content: Text representation of the document contents
            raw_values: Pre-extracted key-value pairs from deterministic parsing

        Returns:
            Agent analysis including extracted entities, cross-references, findings, and narrative.
        """
        logger.info(f"Processing document: {doc_name}")

        # Check for cached response (demo mode or API fallback)
        if self.use_cache and doc_name in CACHED_RESPONSES:
            logger.info(f"Using cached response for: {doc_name}")
            analysis = CACHED_RESPONSES[doc_name]
            self._update_memory(doc_name, analysis)
            return analysis

        # Try live API call
        try:
            analysis = self._call_claude(doc_name, doc_content, raw_values)
        except Exception as e:
            logger.warning(f"Claude API failed ({e}), falling back to cache")
            if doc_name in CACHED_RESPONSES:
                analysis = CACHED_RESPONSES[doc_name]
            else:
                raise

        self._update_memory(doc_name, analysis)
        return analysis

    def _call_claude(
        self, doc_name: str, doc_content: str, raw_values: dict[str, float] | None
    ) -> dict[str, Any]:
        """Make a live Claude API call for document analysis."""
        prompt = ANALYSIS_PROMPT.format(
            company=self.memory.company or "Unknown Company",
            period=self.memory.period or "Unknown Period",
            memory=self.memory.to_context_string(),
            doc_name=doc_name,
            doc_content=doc_content,
        )

        if raw_values:
            prompt += "\n\n## Pre-extracted Values (deterministic, use these exact numbers)\n"
            for label, value in raw_values.items():
                prompt += f"- {label}: ${value:,.2f}\n"

        message = self.client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = message.content[0].text

        # Parse the JSON response
        try:
            cleaned = response_text.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1]
                cleaned = cleaned.rsplit("```", 1)[0]
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse agent response: {response_text[:500]}")
            return {
                "document_type": "other",
                "extracted_entities": {},
                "cross_references": [],
                "findings": [],
                "narrative": "Document processed but analysis parsing failed.",
                "parse_error": True,
            }

    def _update_memory(self, doc_name: str, analysis: dict[str, Any]) -> None:
        """Apply agent analysis results to the engagement memory."""

        # Record the document
        self.memory.record_document(doc_name)

        # Update company/period if discovered
        if not self.memory.company and analysis.get("company_name"):
            self.memory.company = analysis["company_name"]
        if not self.memory.period and analysis.get("period"):
            self.memory.period = analysis["period"]

        # Add extracted entities
        for key, entity_data in analysis.get("extracted_entities", {}).items():
            if isinstance(entity_data, dict) and "value" in entity_data:
                self.memory.add_entity(
                    name=entity_data.get("label", key),
                    doc_name=doc_name,
                    value=entity_data["value"],
                    label=entity_data.get("context", ""),
                )

        # Add cross-references
        for xref_data in analysis.get("cross_references", []):
            self.memory.add_cross_reference(
                CrossReference(
                    from_entity=xref_data.get("from_entity", ""),
                    from_document=xref_data.get("from_document", doc_name),
                    to_entity=xref_data.get("to_entity", ""),
                    to_document=xref_data.get("to_document", ""),
                    status=xref_data.get("status", "pending"),
                    delta=xref_data.get("delta", 0.0),
                    explanation=xref_data.get("explanation", ""),
                )
            )

        # Add findings
        for finding_data in analysis.get("findings", []):
            self.memory.add_finding(
                Finding(
                    finding_type=finding_data.get("type", "observation"),
                    severity=finding_data.get("severity", "medium"),
                    title=finding_data.get("title", "Untitled finding"),
                    description=finding_data.get("description", ""),
                    documents=finding_data.get("documents", [doc_name]),
                    entities=finding_data.get("entities", []),
                    amount=finding_data.get("amount"),
                )
            )

        # Add timeline event
        narrative = analysis.get("narrative", f"Processed {doc_name}")
        finding_count = len(analysis.get("findings", []))
        entity_count = len(analysis.get("extracted_entities", {}))

        event_type = "document_processed"
        if any(f.get("type") == "discrepancy" for f in analysis.get("findings", [])):
            event_type = "discrepancy_flagged"

        self.memory.add_timeline_event(
            event_type=event_type,
            document=doc_name,
            summary=narrative,
            details={
                "entities_extracted": entity_count,
                "findings_count": finding_count,
                "document_type": analysis.get("document_type", "unknown"),
            },
        )

    def get_findings_summary(self) -> str:
        """Generate a text summary of all findings for video narration."""
        findings = self.memory.findings
        if not findings:
            return "No discrepancies found across the documents analyzed."

        lines = [
            f"TieOut analyzed {len(self.memory.documents_processed)} documents "
            f"for {self.memory.company or 'the engagement'}.\n"
        ]

        discrepancies = [f for f in findings if f.finding_type == "discrepancy"]
        risks = [f for f in findings if f.finding_type == "risk"]
        observations = [f for f in findings if f.finding_type == "observation"]

        if discrepancies:
            lines.append(f"Found {len(discrepancies)} discrepancies:\n")
            for i, d in enumerate(discrepancies, 1):
                amount_str = f" (${d.amount:,.0f})" if d.amount else ""
                lines.append(f"{i}. [{d.severity.upper()}] {d.title}{amount_str}")
                lines.append(f"   {d.description}\n")

        if risks:
            lines.append(f"Found {len(risks)} risk indicators:\n")
            for r in risks:
                lines.append(f"- [{r.severity.upper()}] {r.title}: {r.description}\n")

        if observations:
            lines.append(f"Additional observations:\n")
            for o in observations:
                lines.append(f"- {o.title}: {o.description}\n")

        return "\n".join(lines)
