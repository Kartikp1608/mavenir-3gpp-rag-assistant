from pathlib import Path
import sys

sys.path.append(
    str(Path(__file__).resolve().parents[1])
)

from app.ingestion.docx_parser import DOCXParser


def main():

    parser = DOCXParser()

    elements = parser.parse(
        "data/raw/23501-k00/23501-k00.docx"
    )

    print(
        f"Total elements: {len(elements)}"
    )

    for index, element in enumerate(
        elements[:100]
    ):

        print("=" * 100)

        print(
            f"INDEX: {index}"
        )

        print(
            f"TYPE: {element['type']}"
        )

        print(
            f"STYLE: {element['style']}"
        )

        print(
            f"TEXT: {element['text'][:500]}"
        )


if __name__ == "__main__":
    main()