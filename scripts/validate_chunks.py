import json
from collections import Counter
from pathlib import Path


INPUT_PATH = Path(
    "data/processed/ts_23_501.jsonl"
)


def load_chunks():
    with INPUT_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def main():

    chunks = load_chunks()

    print("=" * 80)
    print("3GPP CHUNK QUALITY REPORT")
    print("=" * 80)

    print(
        f"Total chunks: {len(chunks)}"
    )

    print(
        f"Unique chunk IDs: "
        f"{len(set(c['chunk_id'] for c in chunks))}"
    )

    print(
        f"Sections represented: "
        f"{len(set(c['section'] for c in chunks))}"
    )

    print()

    content_types = Counter(
        c["content_type"]
        for c in chunks
    )

    print("Content types:")

    for key, value in content_types.items():
        print(
            f"  {key}: {value}"
        )

    print()

    lengths = [
        len(c["text"])
        for c in chunks
    ]

    print(
        f"Minimum characters: {min(lengths)}"
    )

    print(
        f"Maximum characters: {max(lengths)}"
    )

    print(
        f"Average characters: "
        f"{sum(lengths) / len(lengths):.2f}"
    )

    print()

    oversized = [
        c
        for c in chunks
        if len(c["text"]) > 4000
    ]

    print(
        f"Chunks > 4000 chars: "
        f"{len(oversized)}"
    )

    print()

    if oversized:

        print(
            "Largest chunks:"
        )

        for chunk in sorted(
            oversized,
            key=lambda x: len(x["text"]),
            reverse=True
        )[:10]:

            print(
                f"{chunk['chunk_id']} | "
                f"section={chunk['section']} | "
                f"length={len(chunk['text'])}"
            )

    print()

    missing_metadata = []

    required_fields = [
        "chunk_id",
        "text",
        "retrieval_text",
        "spec_number",
        "version",
        "release",
        "publication_date",
        "title",
        "section",
        "section_title",
        "section_path",
        "content_type",
        "source"
    ]

    for chunk in chunks:

        for field in required_fields:

            if field not in chunk:
                missing_metadata.append(
                    (
                        chunk["chunk_id"],
                        field
                    )
                )

    print(
        f"Missing metadata fields: "
        f"{len(missing_metadata)}"
    )

    if missing_metadata:

        for item in missing_metadata[:20]:
            print(item)


if __name__ == "__main__":
    main()