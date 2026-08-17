from pathlib import Path
import sys
import yaml

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.ingestion.downloader import DocumentDownloader


MANIFEST_PATH = Path("data/specs.yaml")


def main():
    manifest = yaml.safe_load(
        MANIFEST_PATH.read_text()
    )

    downloader = DocumentDownloader()

    for document in manifest["documents"]:

        print(
            f"Downloading TS {document['spec_number']} "
            f"{document['package']}"
        )

        result = downloader.download(
            url=document["url"],
            filename=document["package"]
        )

        print(
            f"Saved: {result['path']}"
        )

        print(
            f"SHA256: {result['sha256']}"
        )


if __name__ == "__main__":
    main()