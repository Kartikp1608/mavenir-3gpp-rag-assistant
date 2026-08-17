import re

from app.ingestion.docx_parser import DocumentElement


SECTION_PATTERN = re.compile(
    r"^\s*"
    r"(?P<number>"
    r"\d+(?:\.\d+)*(?:[A-Za-z])?"
    r")"
    r"(?:\s+|\t+)"
    r"(?P<title>.+?)"
    r"\s*$"
)


class SectionParser:

    def parse(
        self,
        elements: list[DocumentElement]
    ) -> list[dict]:

        sections = []

        current = None
        section_path = []

        for element in elements:

            if element.element_type == "heading":

                match = SECTION_PATTERN.match(
                    element.text
                )

                if match:

                    if current:
                        sections.append(
                            current
                        )

                    number = match.group(
                        "number"
                    )

                    title = match.group(
                        "title"
                    )

                    depth = self._depth(
                        number
                    )

                    section_path = (
                        section_path[:depth - 1]
                    )

                    section_path.append(
                        f"{number} {title}"
                    )

                    current = {
                        "section": number,
                        "section_title": title,
                        "section_path": (
                            section_path.copy()
                        ),
                        "elements": []
                    }

                    continue

            if current is not None:
                current["elements"].append(
                    element
                )

        if current:
            sections.append(current)

        return sections

    @staticmethod
    def _depth(
        section_number: str
    ) -> int:

        return len(
            re.findall(
                r"\d+",
                section_number
            )
        )