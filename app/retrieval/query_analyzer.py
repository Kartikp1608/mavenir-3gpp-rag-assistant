import re
from dataclasses import dataclass


@dataclass
class QueryAnalysis:
    original_query: str
    normalized_query: str
    technical_terms: list[str]
    section_references: list[str]
    intent: str


class QueryAnalyzer:

    SECTION_PATTERN = re.compile(
        r"\b\d+(?:\.\d+)+\b"
    )

    TECHNICAL_TERM_PATTERN = re.compile(
        r"\b[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)+\b"
    )

    DEFINITION_PATTERNS = (
        "what is",
        "what are",
        "define",
        "definition of",
        "explain",
        "meaning of"
    )

    SECTION_PATTERNS = (
        "section",
        "clause",
        "clause number",
        "section number"
    )

    def analyze(
        self,
        query: str
    ) -> QueryAnalysis:

        normalized = query.lower().strip()

        section_references = (
            self.SECTION_PATTERN.findall(
                normalized
            )
        )

        technical_terms = (
            self.TECHNICAL_TERM_PATTERN.findall(
                query
            )
        )

        intent = self._detect_intent(
            normalized,
            section_references
        )

        return QueryAnalysis(
            original_query=query,
            normalized_query=normalized,
            technical_terms=[
                term.lower()
                for term in technical_terms
            ],
            section_references=section_references,
            intent=intent
        )

    def _detect_intent(
        self,
        query: str,
        section_references: list[str]
    ) -> str:

        if (
            section_references
            and any(
                pattern in query
                for pattern in self.SECTION_PATTERNS
            )
        ):
            return "section_lookup"

        if any(
            pattern in query
            for pattern in self.DEFINITION_PATTERNS
        ):
            return "definition"

        if (
            "how" in query
            or "procedure" in query
            or "steps" in query
        ):
            return "procedure"

        if (
            "why" in query
            or "reason" in query
        ):
            return "explanation"

        if (
            "list" in query
            or "which" in query
            or "what are" in query
        ):
            return "enumeration"

        return "general"