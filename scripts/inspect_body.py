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
        f"Non-TOC elements: {len(elements)}"
    )

    for index, element in enumerate(
        elements[:150]
    ):

        print("=" * 100)

        print(f"INDEX: {index}")
        print(f"TYPE: {element.element_type}")
        print(f"STYLE: {element.style}")
        print(f"LEVEL: {element.level}")
        print(f"TEXT: {element.text[:700]}")

        if element.element_type == "table":
            print(
                f"TABLE INDEX: {element.table_index}"
            )

            print(
                f"ROWS: {len(element.rows or [])}"
            )


if __name__ == "__main__":
    main()