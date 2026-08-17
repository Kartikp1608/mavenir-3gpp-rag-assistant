from dataclasses import dataclass
from typing import Optional

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


@dataclass
class DocumentElement:
    element_type: str
    text: str = ""
    style: Optional[str] = None
    level: Optional[int] = None
    table_index: Optional[int] = None
    rows: Optional[list[list[str]]] = None


class DOCXParser:

    def parse(
        self,
        file_path: str
    ) -> list[DocumentElement]:

        document = Document(file_path)

        elements = []
        table_index = 0

        for element in document.element.body.iterchildren():

            if element.tag.endswith("}p"):

                paragraph = Paragraph(
                    element,
                    document
                )

                parsed = self._parse_paragraph(
                    paragraph
                )

                if parsed is not None:
                    elements.append(parsed)

            elif element.tag.endswith("}tbl"):

                table = Table(
                    element,
                    document
                )

                parsed = self._parse_table(
                    table,
                    table_index
                )

                if parsed.text:
                    elements.append(parsed)

                table_index += 1

        return elements

    def _parse_paragraph(
        self,
        paragraph: Paragraph
    ) -> Optional[DocumentElement]:

        text = paragraph.text.strip()

        if not text:
            return None

        style = paragraph.style.name

        if self._is_toc_style(style):
            return None

        level = self._heading_level(style)

        return DocumentElement(
            element_type=(
                "heading"
                if level is not None
                else "paragraph"
            ),
            text=text,
            style=style,
            level=level
        )

    @staticmethod
    def _parse_table(
        table: Table,
        table_index: int
    ) -> DocumentElement:

        rows = []

        for row in table.rows:

            cells = [
                cell.text.strip()
                for cell in row.cells
            ]

            if any(cells):
                rows.append(cells)

        text = "\n".join(
            " | ".join(row)
            for row in rows
        )

        return DocumentElement(
            element_type="table",
            text=text,
            table_index=table_index,
            rows=rows
        )

    @staticmethod
    def _is_toc_style(
        style: str
    ) -> bool:

        return style.lower().startswith("toc")

    @staticmethod
    def _heading_level(
        style: str
    ) -> Optional[int]:

        normalized = style.lower().strip()

        if normalized.startswith("heading"):

            parts = normalized.split()

            if (
                len(parts) == 2
                and parts[1].isdigit()
            ):
                return int(parts[1])

        return None