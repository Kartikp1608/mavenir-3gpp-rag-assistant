from dataclasses import dataclass


@dataclass
class Citation:

    citation_id: str
    spec_number: str
    section: str
    section_title: str
    version: str
    release: str
    chunk_id: str

    @property
    def display(self) -> str:

        return (
            f"3GPP TS {self.spec_number}, "
            f"Clause {self.section} "
            f"({self.section_title}), "
            f"Version {self.version}, "
            f"{self.release}"
        )


def build_citations(
    chunks
):

    citations = []

    for index, chunk in enumerate(
        chunks,
        start=1
    ):

        citations.append(
            Citation(
                citation_id=f"S{index}",
                spec_number=chunk.spec_number,
                section=chunk.section,
                section_title=chunk.section_title,
                version=chunk.version,
                release=chunk.release,
                chunk_id=chunk.chunk_id
            )
        )

    return citations