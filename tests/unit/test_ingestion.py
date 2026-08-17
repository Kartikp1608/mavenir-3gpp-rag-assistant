import json
from pathlib import Path


DATASET = Path(
    "data/processed/ts_23_501.jsonl"
)


def load_chunks():

    with DATASET.open(
        "r",
        encoding="utf-8"
    ) as file:

        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def test_chunks_exist():

    chunks = load_chunks()

    assert len(chunks) > 0


def test_chunk_ids_are_unique():

    chunks = load_chunks()

    ids = [
        chunk["chunk_id"]
        for chunk in chunks
    ]

    assert len(ids) == len(set(ids))


def test_required_metadata_exists():

    chunks = load_chunks()

    required = {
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
    }

    for chunk in chunks:

        assert required.issubset(
            chunk.keys()
        )


def test_document_metadata():

    chunks = load_chunks()

    for chunk in chunks:

        assert chunk["spec_number"] == "23.501"
        assert chunk["version"] == "20.0.0"
        assert chunk["release"] == "Rel-20"


def test_retrieval_text_contains_context():

    chunks = load_chunks()

    for chunk in chunks[:100]:

        assert (
            "3GPP TS 23.501"
            in chunk["retrieval_text"]
        )

        assert (
            chunk["text"]
            in chunk["retrieval_text"]
        )


def test_section_path_is_not_empty():

    chunks = load_chunks()

    for chunk in chunks:

        assert len(
            chunk["section_path"]
        ) > 0

def test_rm_registered_section():

    chunks = load_chunks()

    matches = [
        chunk
        for chunk in chunks
        if chunk["section"] == "5.3.2.2.3"
    ]

    assert len(matches) > 0

    for chunk in matches:

        assert (
            chunk["section_title"]
            == "RM-REGISTERED state"
        )

        assert (
            "5.3 Registration and Connection Management"
            in chunk["section_path"]
        )

        assert (
            "5.3.2 Registration Management"
            in chunk["section_path"]
        )

        assert (
            "5.3.2.2 5GS Registration Management states"
            in chunk["section_path"]
        )