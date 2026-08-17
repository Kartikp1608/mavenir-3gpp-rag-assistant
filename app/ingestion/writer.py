import json
from pathlib import Path


class JSONLWriter:

    def write(
        self,
        chunks,
        output_path: str,
        metadata: dict
    ):

        path = Path(output_path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with path.open(
            "w",
            encoding="utf-8"
        ) as file:

            for chunk in chunks:

                record = {
                    "chunk_id": chunk.chunk_id,
                    "text": chunk.text,
                    "retrieval_text": chunk.retrieval_text,
                    "spec_number": metadata[
                        "spec_number"
                    ],
                    "version": metadata[
                        "version"
                    ],
                    "release": metadata[
                        "release"
                    ],
                    "publication_date": metadata[
                        "publication_date"
                    ],
                    "title": metadata[
                        "title"
                    ],
                    "section": chunk.section,
                    "section_title": chunk.section_title,
                    "section_path": chunk.section_path,
                    "content_type": chunk.content_type,
                    "source": "3GPP"
                }

                file.write(
                    json.dumps(
                        record,
                        ensure_ascii=False
                    )
                    + "\n"
                )