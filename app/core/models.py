from dataclasses import dataclass
from typing import Optional


@dataclass
class DocumentMetadata:
    document_id: str
    spec_number: str
    version: str
    release: Optional[str]
    title: str
    section: Optional[str]
    section_title: Optional[str]
    page_start: Optional[int]
    page_end: Optional[int]
    source: str


@dataclass
class DocumentChunk:
    chunk_id: str
    text: str
    metadata: DocumentMetadata


@dataclass
class SourceReference:
    chunk_id: str
    spec_number: str
    version: str
    release: Optional[str]
    section: Optional[str]
    section_title: Optional[str]
    page_start: Optional[int]
    page_end: Optional[int]
    source: str


@dataclass
class RetrievedChunk:
    chunk_id: str
    text: str
    source: SourceReference
    score: float
    retrieval_method: str


@dataclass
class QueryAnalysis:
    original_query: str
    intent: str
    specification: Optional[str] = None
    section: Optional[str] = None
    release: Optional[str] = None
    entities: Optional[list[str]] = None
    keywords: Optional[list[str]] = None


@dataclass
class Claim:
    claim_id: str
    text: str
    supported: bool
    evidence_ids: list[str]
    confidence: float


@dataclass
class Answer:
    text: str
    grounded: bool
    abstained: bool
    claims: list[Claim]
    sources: list[SourceReference]
    groundedness_score: float