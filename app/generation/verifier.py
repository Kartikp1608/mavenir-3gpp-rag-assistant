import json
import re

from google.genai import types


class GroundednessVerifier:

    def __init__(self, client, model, threshold=0.75):
        self.client = client
        self.model = model
        self.threshold = threshold

    def verify(self, question, answer, evidence):

        evidence_text = "\n\n".join(
            [
                (
                    f"[{i}] "
                    f"TS {item.spec_number}, "
                    f"Clause {item.section}, "
                    f"{item.section_title}\n"
                    f"{item.text}"
                )
                for i, item in enumerate(evidence, start=1)
            ]
        )

        prompt = f"""
You are a strict factual verifier for a 3GPP standards
question-answering system.

Your task is to determine whether the answer is completely
supported by the supplied evidence.

USER QUESTION:
{question}

ANSWER:
{answer}

EVIDENCE:
{evidence_text}

Rules:

1. Evaluate factual claims only.
2. A claim is supported only if the evidence explicitly supports it.
3. Do not use outside knowledge.
4. Do not assume that a related statement proves a claim.
5. If the answer says the evidence is insufficient, verify whether
   that statement is justified by the evidence.
6. Citation identifiers in the answer are not proof by themselves.
7. Pay special attention to normative words such as shall, shall not,
   should, should not, may, and can.
8. Penalize claims that combine information from different clauses
   incorrectly.
9. If the answer contains unsupported factual claims, mark it
   unsupported.

Return ONLY valid JSON:

{{
  "grounded": true,
  "score": 0.0,
  "claims": [
    {{
      "claim": "...",
      "supported": true,
      "evidence": ["1"]
    }}
  ],
  "reason": "..."
}}

The score must be between 0 and 1.
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0,
                response_mime_type="application/json",
            )
        )

        result = json.loads(response.text)

        score = float(result.get("score", 0.0))

        result["grounded"] = (
            result.get("grounded", False)
            and score >= self.threshold
        )

        result["score"] = score

        return result