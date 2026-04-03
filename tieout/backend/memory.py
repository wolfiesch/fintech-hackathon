"""
TieOut Engagement Memory - persistent cross-document financial intelligence.

The memory accumulates understanding as documents arrive one by one,
tracking entities across sources and flagging when numbers don't tie.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class EntitySource:
    """A single observation of an entity from a specific document."""
    document: str
    value: float
    label: str
    timestamp: float = field(default_factory=time.time)


@dataclass
class Entity:
    """A financial entity tracked across multiple document sources."""
    name: str
    sources: dict[str, EntitySource] = field(default_factory=dict)
    status: str = "pending"  # pending | consistent | discrepancy
    delta: float | None = None

    def add_source(self, doc_name: str, value: float, label: str) -> None:
        self.sources[doc_name] = EntitySource(
            document=doc_name, value=value, label=label
        )
        self._recompute_status()

    def _recompute_status(self) -> None:
        if len(self.sources) < 2:
            self.status = "pending"
            self.delta = None
            return
        values = [s.value for s in self.sources.values()]
        max_delta = max(values) - min(values)
        # Tolerance: $1 for rounding, or 0.5% relative
        threshold = max(1.0, 0.005 * max(abs(v) for v in values))
        if max_delta <= threshold:
            self.status = "consistent"
            self.delta = 0.0
        else:
            self.status = "discrepancy"
            self.delta = max_delta

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "sources": {
                k: {"document": v.document, "value": v.value, "label": v.label}
                for k, v in self.sources.items()
            },
            "status": self.status,
            "delta": self.delta,
        }


@dataclass
class CrossReference:
    """A link between two entities that should tie out."""
    from_entity: str
    from_document: str
    to_entity: str
    to_document: str
    status: str  # consistent | discrepancy
    delta: float
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "from_entity": self.from_entity,
            "from_document": self.from_document,
            "to_entity": self.to_entity,
            "to_document": self.to_document,
            "status": self.status,
            "delta": self.delta,
            "explanation": self.explanation,
        }


@dataclass
class Finding:
    """A flagged discrepancy or observation."""
    finding_type: str  # discrepancy | observation | risk
    severity: str  # high | medium | low
    title: str
    description: str
    documents: list[str]
    entities: list[str]
    amount: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.finding_type,
            "severity": self.severity,
            "title": self.title,
            "description": self.description,
            "documents": self.documents,
            "entities": self.entities,
            "amount": self.amount,
        }


@dataclass
class TimelineEvent:
    """A chronological record of what the agent learned."""
    timestamp: float
    event_type: str  # document_processed | cross_reference_found | discrepancy_flagged
    document: str
    summary: str
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "event_type": self.event_type,
            "document": self.document,
            "summary": self.summary,
            "details": self.details,
        }


class EngagementMemory:
    """
    Cross-document financial memory for a single engagement.

    As documents arrive, the memory:
    1. Records all extracted financial entities with their sources
    2. Builds cross-references between entities that should tie
    3. Flags discrepancies where numbers from different docs don't match
    4. Maintains a chronological timeline of discoveries
    """

    def __init__(self, company: str = "", period: str = "") -> None:
        self.company = company
        self.period = period
        self.documents_processed: list[str] = []
        self.entities: dict[str, Entity] = {}
        self.cross_references: list[CrossReference] = []
        self.findings: list[Finding] = []
        self.timeline: list[TimelineEvent] = []

    def add_entity(self, name: str, doc_name: str, value: float, label: str) -> Entity:
        """Record an entity value from a document source."""
        key = name.lower().replace(" ", "_")
        if key not in self.entities:
            self.entities[key] = Entity(name=name)
        self.entities[key].add_source(doc_name, value, label)
        return self.entities[key]

    def add_cross_reference(self, xref: CrossReference) -> None:
        self.cross_references.append(xref)

    def add_finding(self, finding: Finding) -> None:
        self.findings.append(finding)

    def add_timeline_event(
        self,
        event_type: str,
        document: str,
        summary: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.timeline.append(
            TimelineEvent(
                timestamp=time.time(),
                event_type=event_type,
                document=document,
                summary=summary,
                details=details or {},
            )
        )

    def record_document(self, doc_name: str) -> None:
        if doc_name not in self.documents_processed:
            self.documents_processed.append(doc_name)

    def get_discrepancies(self) -> list[Finding]:
        return [f for f in self.findings if f.finding_type == "discrepancy"]

    def to_dict(self) -> dict[str, Any]:
        return {
            "company": self.company,
            "period": self.period,
            "documents_processed": self.documents_processed,
            "entities": {k: v.to_dict() for k, v in self.entities.items()},
            "cross_references": [x.to_dict() for x in self.cross_references],
            "findings": [f.to_dict() for f in self.findings],
            "timeline": [t.to_dict() for t in self.timeline],
        }

    def to_context_string(self) -> str:
        """Serialize memory as a readable string for the LLM prompt."""
        import json
        return json.dumps(self.to_dict(), indent=2, default=str)

    def reset(self) -> None:
        self.company = ""
        self.period = ""
        self.documents_processed.clear()
        self.entities.clear()
        self.cross_references.clear()
        self.findings.clear()
        self.timeline.clear()
