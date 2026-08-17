from pathlib import Path
import hashlib
import requests


class DocumentDownloader:

    def __init__(self, output_dir: str = "data/raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def download(self, url: str, filename: str) -> dict:
        output_path = self.output_dir / filename

        response = requests.get(
            url,
            timeout=120
        )
        response.raise_for_status()

        output_path.write_bytes(response.content)

        checksum = hashlib.sha256(
            response.content
        ).hexdigest()

        return {
            "path": str(output_path),
            "filename": filename,
            "sha256": checksum,
            "size_bytes": len(response.content)
        }