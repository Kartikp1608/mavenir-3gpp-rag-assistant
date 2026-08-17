from pathlib import Path
from zipfile import ZipFile


class ArchiveExtractor:

    def __init__(self, output_dir: str = "data/raw"):
        self.output_dir = Path(output_dir)

    def extract(self, archive_path: str) -> list[str]:

        archive = Path(archive_path)

        extraction_dir = (
            self.output_dir /
            archive.stem
        )

        extraction_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        with ZipFile(archive, "r") as zip_file:
            zip_file.extractall(extraction_dir)

        files = [
            str(path)
            for path in extraction_dir.rglob("*")
            if path.is_file()
        ]

        return files