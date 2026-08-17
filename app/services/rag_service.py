from app.generation.prompts import (
    SYSTEM_PROMPT,
    build_user_prompt
)

from app.generation.verifier import (
    GroundednessVerifier
)


class RAGService:

    def __init__(
        self,
        retriever,
        llm
    ):

        self.retriever = retriever
        self.llm = llm

        self.verifier = GroundednessVerifier(
            client=llm.get_client(),
            model=llm.model,
            threshold=0.75
        )

    def answer(self, question):

        analysis, results = self.retriever.retrieve(
            question,
            limit=8,
            candidate_limit=20
        )

        if not results:

            return {
                "question": question,
                "answer": (
                    "The provided 3GPP documentation does not "
                    "contain sufficient evidence to answer this question."
                ),
                "grounded": False,
                "groundedness_score": 0.0,
                "sources": [],
                "retrieval": analysis
            }

        user_prompt = build_user_prompt(
            question,
            results
        )

        answer = self.llm.generate(
            SYSTEM_PROMPT,
            user_prompt
        )

        verification = self.verifier.verify(
            question=question,
            answer=answer,
            evidence=results
        )

        sources = []

        for index, chunk in enumerate(
            results,
            start=1
        ):

            sources.append(
                {
                    "citation_id": f"S{index}",
                    "spec_number": chunk.spec_number,
                    "version": chunk.version,
                    "release": chunk.release,
                    "section": chunk.section,
                    "section_title": chunk.section_title,
                    "chunk_id": chunk.chunk_id
                }
            )

        if not verification["grounded"]:

            return {
                "question": question,
                "answer": (
                    "The available 3GPP evidence is not "
                    "sufficient to provide a reliably grounded answer."
                ),
                "grounded": False,
                "groundedness_score": verification["score"],
                "verification": verification,
                "sources": sources,
                "retrieval": analysis
            }

        return {
            "question": question,
            "answer": answer,
            "grounded": True,
            "groundedness_score": verification["score"],
            "verification": verification,
            "sources": sources,
            "retrieval": analysis
        }