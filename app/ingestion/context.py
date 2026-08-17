class ChunkContextEnricher:

    def enrich(
        self,
        chunks,
        spec_number: str,
        version: str,
        release: str,
        title: str
    ):

        for chunk in chunks:

            context = "\n".join(
                [
                    f"3GPP TS {spec_number}",
                    f"Version: {version}",
                    f"Release: {release}",
                    f"Specification: {title}",
                    f"Section: {chunk.section}",
                    f"Section title: {chunk.section_title}",
                    "Section hierarchy:",
                    *[
                        f"- {path}"
                        for path in chunk.section_path
                    ]
                ]
            )

            chunk.retrieval_text = (
                context
                + "\n\n"
                + chunk.text
            )

        return chunks