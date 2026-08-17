import re
from dataclasses import dataclass


SECTION_PATTERN = re.compile(
    r"^\s*"
    r"(?P<number>"
    r"\d+(?:\.\d+)*(?:[A-Za-z])?"
    r")"
    r"(?:\s+|\t+)"
    r"(?P<title>.+?)"
    r"\s*$"
)


@dataclass
class SectionContext:
    number: str
    title: str
    path: list[str]


class SectionResolver:

    def resolve(
        self,
        section_number: str,
        section_title: str,
        current_path: list[str]
    ) -> SectionContext:

        depth = self._depth(
            section_number
        )

        path = current_path[:depth - 1]

        path.append(
            f"{section_number} {section_title}"
        )

        return SectionContext(
            number=section_number,
            title=section_title,
            path=path
        )

    @staticmethod
    def _depth(
        section_number: str
    ) -> int:

        parts = re.findall(
            r"\d+",
            section_number
        )

        return len(parts)