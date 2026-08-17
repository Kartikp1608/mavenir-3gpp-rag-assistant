from dataclasses import dataclass
import re

from app.ingestion.docx_parser import DocumentElement


@dataclass
class Chunk:
    chunk_id: str
    text: str
    retrieval_text: str
    section: str
    section_title: str
    section_path: list[str]
    content_type: str


class SectionAwareChunker:

    def __init__(
        self,
        max_chars: int = 3000,
        overlap_chars: int = 300,
        min_split_chars: int = 500
    ):
        self.max_chars = max_chars
        self.overlap_chars = overlap_chars
        self.min_split_chars = min_split_chars

    def chunk_sections(
        self,
        sections: list[dict]
    ) -> list[Chunk]:

        chunks = []

        for section in sections:

            elements = section["elements"]

            if not elements:
                continue

            blocks = []

            for element in elements:

                if not element.text.strip():
                    continue

                blocks.extend(
                    self._atomic_blocks(element)
                )

            text_chunks = self._build_chunks(
                blocks
            )

            for index, text in enumerate(
                text_chunks
            ):

                chunk_id = self._build_chunk_id(
                    section["section"],
                    index
                )

                content_type = self._content_type(
                    text
                )

                chunks.append(
                    Chunk(
                        chunk_id=chunk_id,
                        text=text,
                        retrieval_text="",
                        section=section["section"],
                        section_title=section[
                            "section_title"
                        ],
                        section_path=section[
                            "section_path"
                        ],
                        content_type=content_type
                    )
                )

        return chunks

    def _atomic_blocks(
        self,
        element: DocumentElement
    ) -> list[str]:

        if element.element_type == "table":

            table_blocks = self._split_table(
                element.text
            )

            return [
                "TABLE\n" + block
                for block in table_blocks
            ]

        return self._split_paragraph(
            element.text
        )

    def _split_paragraph(
        self,
        text: str
    ) -> list[str]:

        text = self._normalize_text(text)

        if len(text) <= self.max_chars:
            return [text]

        sentences = re.split(
            r"(?<=[.!?])\s+",
            text
        )

        blocks = []
        current = ""

        for sentence in sentences:

            if not sentence:
                continue

            if len(sentence) > self.max_chars:

                if current:
                    blocks.append(
                        current.strip()
                    )
                    current = ""

                blocks.extend(
                    self._hard_split(
                        sentence
                    )
                )

                continue

            candidate = (
                sentence
                if not current
                else current
                + " "
                + sentence
            )

            if len(candidate) <= self.max_chars:

                current = candidate

            else:

                if current:
                    blocks.append(
                        current.strip()
                    )

                current = sentence

        if current:
            blocks.append(
                current.strip()
            )

        return blocks

    def _split_table(
        self,
        text: str
    ) -> list[str]:

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        if not lines:
            return []

        blocks = []
        current = ""

        for line in lines:

            candidate = (
                line
                if not current
                else current
                + "\n"
                + line
            )

            if len(candidate) <= self.max_chars:

                current = candidate

            else:

                if current:
                    blocks.append(
                        current
                    )

                if len(line) <= self.max_chars:

                    current = line

                else:

                    blocks.extend(
                        self._hard_split(
                            line
                        )
                    )

                    current = ""

        if current:
            blocks.append(current)

        return blocks

    def _build_chunks(
        self,
        blocks: list[str]
    ) -> list[str]:

        chunks = []
        current = ""

        for block in blocks:

            if not block:
                continue

            if not current:

                current = block
                continue

            candidate = (
                current
                + "\n\n"
                + block
            )

            if len(candidate) <= self.max_chars:

                current = candidate

            else:

                chunks.append(
                    current.strip()
                )

                overlap = self._get_overlap(
                    current
                )

                current = (
                    overlap
                    + "\n\n"
                    + block
                ).strip()

                if len(current) > self.max_chars:

                    split_current = (
                        self._hard_split(
                            current
                        )
                    )

                    chunks.extend(
                        split_current[:-1]
                    )

                    current = (
                        split_current[-1]
                    )

        if current:
            chunks.append(
                current.strip()
            )

        return chunks

    def _get_overlap(
        self,
        text: str
    ) -> str:

        if len(text) <= self.overlap_chars:
            return text

        return text[
            -self.overlap_chars:
        ]

    def _hard_split(
        self,
        text: str
    ) -> list[str]:

        return [
            text[index:index + self.max_chars]
            for index in range(
                0,
                len(text),
                self.max_chars
            )
        ]

    @staticmethod
    def _normalize_text(
        text: str
    ) -> str:

        text = text.replace(
            "\xa0",
            " "
        )

        text = re.sub(
            r"[ \t]+",
            " ",
            text
        )

        text = re.sub(
            r"\n{3,}",
            "\n\n",
            text
        )

        return text.strip()

    @staticmethod
    def _content_type(
        text: str
    ) -> str:

        if text.startswith("TABLE"):
            return "table"

        return "text"

    @staticmethod
    def _build_chunk_id(
        section: str,
        index: int
    ) -> str:

        normalized = (
            section
            .replace(".", "_")
            .replace("-", "_")
        )

        return (
            f"23_501_{normalized}_"
            f"{index:03d}"
        )