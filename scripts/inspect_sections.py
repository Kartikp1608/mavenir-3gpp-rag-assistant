from pathlib import Path
import sys

sys.path.append(
    str(Path(__file__).resolve().parents[1])
)

from app.ingestion.docx_parser import DOCXParser
from app.ingestion.section_parser import SectionParser


def main():

    parser = DOCXParser()

    elements = parser.parse(
        "data/raw/23501-k00/23501-k00.docx"
    )

    section_parser = SectionParser()

    sections = section_parser.parse(
        elements
    )

    print(
        f"Sections detected: {len(sections)}"
    )

    for section in sections[:100]:

        print("=" * 100)

        print(
            f"Section: {section['section']}"
        )

        print(
            f"Title: {section['section_title']}"
        )

        print(
            "Path:"
        )

        for item in section[
            "section_path"
        ]:
            print(
                f"  {item}"
            )

        print(
            f"Elements: "
            f"{len(section['elements'])}"
        )


if __name__ == "__main__":
    main()