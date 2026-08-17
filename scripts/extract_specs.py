from pathlib import Path
import sys

sys.path.append(
    str(Path(__file__).resolve().parents[1])
)

from app.ingestion.extractor import ArchiveExtractor


def main():

    extractor = ArchiveExtractor()

    archive = "data/raw/23501-k00.zip"

    files = extractor.extract(
        archive
    )

    print(f"Extracted files: {len(files)}")

    for file in files:
        print(file)


if __name__ == "__main__":
    main()