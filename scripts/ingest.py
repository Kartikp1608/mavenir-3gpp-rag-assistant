import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.path.append(
    str(Path(__file__).resolve().parents[1])
)

from app.ingestion.docx_parser import DOCXParser
from app.ingestion.section_parser import SectionParser
from app.ingestion.metadata import (
    SpecificationMetadataExtractor
)
from app.ingestion.chunker import (
    SectionAwareChunker
)
from app.ingestion.context import (
    ChunkContextEnricher
)
from app.ingestion.writer import JSONLWriter


ZIP_PATH = Path(
    "data/raw/23501-k00.zip"
)

DOCX_PATH = Path(
    "data/raw/23501-k00.docx"
)

OUTPUT_PATH = Path(
    "data/processed/ts_23_501.jsonl"
)


def calculate_sha256(path: Path) -> str:

    digest = hashlib.sha256()

    with path.open("rb") as file:

        for block in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            digest.update(block)

    return digest.hexdigest()


def extract_docx():

    with zipfile.ZipFile(
        ZIP_PATH,
        "r"
    ) as archive:

        docx_files = [
            name
            for name in archive.namelist()
            if name.lower().endswith(".docx")
        ]

        if len(docx_files) != 1:

            raise RuntimeError(
                "Expected exactly one DOCX "
                "in the archive"
            )

        with archive.open(
            docx_files[0]
        ) as source:

            with DOCX_PATH.open(
                "wb"
            ) as target:

                target.write(
                    source.read()
                )


def main():

    extract_docx()

    parser = DOCXParser()

    elements = parser.parse(
        str(DOCX_PATH)
    )

    metadata_text = "\n".join(
        element.text
        for element in elements
        if element.element_type == "table"
    )[:10000]

    metadata_extractor = (
        SpecificationMetadataExtractor()
    )

    metadata = metadata_extractor.extract(
        metadata_text
    )

    section_parser = SectionParser()

    sections = section_parser.parse(
        elements
    )

    chunker = SectionAwareChunker()

    chunks = chunker.chunk_sections(
        sections
    )

    enricher = ChunkContextEnricher()

    chunks = enricher.enrich(
        chunks,
        metadata.spec_number,
        metadata.version,
        metadata.release,
        metadata.title
    )

    metadata_dict = {
        "spec_number": metadata.spec_number,
        "version": metadata.version,
        "release": metadata.release,
        "publication_date": (
            metadata.publication_date
        ),
        "title": metadata.title,
        "source": "3GPP",
        "source_sha256": (
            calculate_sha256(
                ZIP_PATH
            )
        )
    }

    writer = JSONLWriter()

    writer.write(
        chunks,
        str(OUTPUT_PATH),
        metadata_dict
    )

    manifest_path = Path(
        "data/processed/manifest.json"
    )

    manifest_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    manifest_path.write_text(
        json.dumps(
            {
                "document": metadata_dict,
                "sections": len(sections),
                "chunks": len(chunks)
            },
            indent=2
        ),
        encoding="utf-8"
    )

    print(
        f"Elements: {len(elements)}"
    )

    print(
        f"Sections: {len(sections)}"
    )

    print(
        f"Chunks: {len(chunks)}"
    )

    print(
        f"Output: {OUTPUT_PATH}"
    )


if __name__ == "__main__":
    main()