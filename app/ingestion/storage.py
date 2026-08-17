import json
from pathlib import Path
from dataclasses import asdict

from app.core.models import DocumentChunk


class ChunkStorage:

    def save(
        self,
        chunks: list[DocumentChunk],
        output_path: str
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

                record = asdict(chunk)

                file.write(
                    json.dumps(
                        record,
                        ensure_ascii=False
                    )
                )

                file.write("\n")