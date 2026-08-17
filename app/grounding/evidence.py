from dataclasses import dataclass

from app.retrieval.retriever import (
    RetrievalResult
)


@dataclass
class EvidenceDecision:

    sufficient: bool
    reason: str
    selected_chunks: list[
        RetrievalResult
    ]


class EvidenceEvaluator:

    def __init__(
        self,
        minimum_results: int = 1
    ):

        self.minimum_results = (
            minimum_results
        )

    def evaluate(
        self,
        results: list[RetrievalResult]
    ) -> EvidenceDecision:

        if not results:

            return EvidenceDecision(
                sufficient=False,
                reason=(
                    "No relevant evidence "
                    "was retrieved."
                ),
                selected_chunks=[]
            )

        selected = results[:5]

        if len(selected) < self.minimum_results:

            return EvidenceDecision(
                sufficient=False,
                reason=(
                    "Insufficient retrieval "
                    "evidence."
                ),
                selected_chunks=[]
            )

        return EvidenceDecision(
            sufficient=True,
            reason=(
                "Relevant evidence was "
                "retrieved."
            ),
            selected_chunks=selected
        )