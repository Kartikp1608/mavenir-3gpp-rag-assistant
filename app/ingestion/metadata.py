import re
from dataclasses import dataclass


@dataclass
class SpecificationMetadata:
    spec_number: str
    version: str
    release: str
    publication_date: str
    title: str


class SpecificationMetadataExtractor:

    HEADER_PATTERN = re.compile(
        r"3GPP\s+TS\s+"
        r"(?P<spec>\d+\.\d+)\s+"
        r"V(?P<version>\d+\.\d+\.\d+)\s+"
        r"\((?P<date>\d{4}-\d{2})\)"
    )

    RELEASE_PATTERN = re.compile(
        r"\(Release\s+(?P<release>\d+)\)"
    )

    TITLE_PATTERN = re.compile(
        r"System architecture for the 5G System \(5GS\)"
    )

    def extract(
        self,
        text: str
    ) -> SpecificationMetadata:

        header_match = self.HEADER_PATTERN.search(
            text
        )

        if not header_match:
            raise ValueError(
                "Could not extract 3GPP specification metadata"
            )

        release_match = self.RELEASE_PATTERN.search(
            text
        )

        if not release_match:
            raise ValueError(
                "Could not extract 3GPP release"
            )

        title_match = self.TITLE_PATTERN.search(
            text
        )

        title = (
            title_match.group(0)
            if title_match
            else ""
        )

        return SpecificationMetadata(
            spec_number=header_match.group("spec"),
            version=header_match.group("version"),
            release=f"Rel-{release_match.group('release')}",
            publication_date=header_match.group("date"),
            title=title
        )