
# 3GPP Standards Intelligence Assistant

A Retrieval-Augmented Generation (RAG) based question-answering system
for 3GPP telecommunications standards documentation.

The system is designed to provide grounded answers from authoritative
3GPP specifications while minimizing unsupported model-generated content.

## Overview

This project implements a production-oriented RAG pipeline for querying
3GPP standards documentation.

The current knowledge base is based on:

- 3GPP TS 23.501
- System architecture for the 5G System (5GS)
- Release 20
- Version 20.0.0

The system combines semantic retrieval, lexical retrieval, hybrid
ranking, LLM generation, source citations, and groundedness verification.

## Architecture

```text
                         User Query
                              |
                              v
                       FastAPI REST API
                              |
                              v
                       Query Analyzer
                              |
                              v
                 +--------------------------+
                 |     Hybrid Retrieval     |
                 |                          |
                 |  Dense Retrieval         |
                 |       +                  |
                 |  BM25 Retrieval          |
                 |       |                  |
                 |       v                  |
                 |  Reciprocal Rank Fusion  |
                 +------------+-------------+
                              |
                              v
                       Retrieved Evidence
                              |
                              v
                       Gemini 2.5 Flash
                              |
                              v
                    Groundedness Verification
                              |
                              v
                       Citation Generation
                              |
                              v
                         Final Answer
Key Features
Structure-aware 3GPP document ingestion
Metadata-preserving document chunks
Section and section-hierarchy information
Dense semantic retrieval
BM25 lexical retrieval
Reciprocal Rank Fusion (RRF)
Qdrant vector database
Gemini 2.5 Flash generation
Source-level citations
Groundedness verification
Abstention for unsupported questions
Retrieval evaluation using MRR and Recall
FastAPI REST API
Unit tests for ingestion components
Knowledge Base

The current implementation uses 3GPP TS 23.501:

System architecture for the 5G System (5GS)

Version:

20.0.0

Release:

Rel-20

The processed specification currently contains:

1,601 chunks
848 represented sections

Each chunk retains metadata including:

Specification number
Version
Release
Publication date
Section number
Section title
Section hierarchy
Source
Chunk ID

This metadata is preserved throughout retrieval and is used to generate
traceable citations.

Retrieval Pipeline
1. Dense Retrieval

Dense retrieval uses:

BAAI/bge-base-en-v1.5

This captures semantic similarity between the user question and
technical specification content.

2. BM25 Retrieval

BM25 provides lexical matching for technical terminology.

This is particularly useful for standards documentation where exact
terms such as:

RM-REGISTERED
CM-IDLE
AMF
N1
N2
N3

can be highly significant.

3. Hybrid Retrieval

Dense and BM25 results are combined using Reciprocal Rank Fusion.

The goal is to combine:

Semantic understanding
        +
Exact terminology matching

rather than relying on a single retrieval strategy.

4. Reranking

A cross-encoder reranker is also implemented and evaluated as an
additional retrieval stage.

The retrieval evaluation showed that the current hybrid configuration
performed better than the evaluated reranked configuration on the
available benchmark.

Retrieval Evaluation

The system was evaluated using a manually prepared set of
3GPP-specific technical questions.

Method	MRR@10	Recall@1	Recall@5	Recall@10
Dense	0.7033	0.6000	0.8667	0.8667
BM25	0.6389	0.4667	0.8667	0.8667
Hybrid	0.7689	0.6667	0.9333	0.9333
Reranked	0.6244	0.4000	0.9333	0.9333

The hybrid retrieval configuration achieved the strongest overall
results in the current evaluation.

Rather than assuming that an additional reranking stage always
improves retrieval, the project evaluates the alternatives empirically.

Hallucination Mitigation

The objective is to minimize unsupported answers rather than claim
that hallucinations can be mathematically eliminated.

The system uses multiple controls:

The LLM receives retrieved 3GPP evidence as its factual context.
The generation prompt instructs the model to remain within the
supplied evidence.
Responses contain source citations.
A groundedness verification stage evaluates generated claims.
Unsupported questions can be answered through controlled
abstention when sufficient evidence is unavailable.

This creates a separation between:

Retrieval
    |
    v
Evidence
    |
    v
Generation
    |
    v
Verification
    |
    v
Response
Example
Question
What is the RM-REGISTERED state?
Expected behavior

The system retrieves the relevant 3GPP clauses, generates an answer
using those clauses as evidence, and returns citations identifying the
supporting specification sections.

Example citation:

3GPP TS 23.501
Section 5.3.2.2.3
RM-REGISTERED state
Out-of-Scope Questions

The system is intentionally designed not to fabricate answers when
the requested information is not present in the supplied standards
knowledge base.

For example:

What is the exact price of a 5G base station manufactured by Mavenir?

The system should not invent a price or use general model knowledge
to answer the question.

Instead, it should indicate that the provided 3GPP documentation does
not contain sufficient information to answer the question.

Project Structure
mavenir/
|
├── app/
│   ├── api/
│   │   └── main.py
│   │
│   ├── generation/
│   │   ├── llm.py
│   │   └── ...
│   │
│   ├── ingestion/
│   │   ├── parser.py
│   │   ├── chunker.py
│   │   └── ...
│   │
│   ├── retrieval/
│   │   ├── vector_store.py
│   │   ├── retriever.py
│   │   └── ...
│   │
│   └── services/
│       └── rag_service.py
│
├── data/
│   └── processed/
│
├── scripts/
│   ├── ingest.py
│   ├── index_vectors.py
│   ├── evaluate_retrieval.py
│   ├── test_vector_search.py
│   ├── test_bm25.py
│   ├── test_hybrid_retrieval.py
│   ├── test_reranker.py
│   ├── debug_reranker.py
│   └── validate_chunks.py
│
├── tests/
│   └── unit/
│
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
Setup
1. Clone the repository
git clone <repository-url>
cd mavenir
2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate
3. Install dependencies
pip install -r requirements.txt
4. Configure environment variables
cp .env.example .env

Configure the Gemini API key:

LLM_API_KEY=<your-api-key>
LLM_MODEL=gemini-2.5-flash

Do not commit .env to source control.

5. Start Qdrant
docker compose up -d
6. Prepare the knowledge base

The ingestion pipeline processes the supplied 3GPP specification and
creates metadata-rich chunks.

python scripts/ingest.py
7. Index vectors
python scripts/index_vectors.py
8. Start the API
uvicorn app.api.main:app --reload

The API will be available at:

http://127.0.0.1:8000
API
Health Check
GET /health
Query
POST /query
Content-Type: application/json

Example:

curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the RM-REGISTERED state?"}'
Design Decisions
Why Hybrid Retrieval?

3GPP specifications contain highly specialized terminology, clause
references, abbreviations, and normative language.

Dense retrieval provides semantic matching while BM25 preserves
important lexical signals.

Combining both approaches provides more robust retrieval than relying
on either approach alone.

Why Qdrant?

Qdrant provides persistent vector storage and clean separation between
the application layer and vector retrieval infrastructure.

It can also be replaced by another vector database without changing
the higher-level RAG service architecture.

Why Gemini?

Gemini 2.5 Flash provides a practical balance between response quality,
latency, and API cost for a technical question-answering application.

The LLM is deliberately placed after retrieval so that generation is
constrained by the retrieved evidence.

Why FastAPI?

FastAPI provides a lightweight REST interface around the RAG pipeline
and keeps the application decoupled from any particular frontend.

A frontend is intentionally not included because the assessment focuses
on the RAG system, retrieval quality, grounding, and software design.

Testing

Run the unit tests:

pytest

Validate the generated chunks:

python scripts/validate_chunks.py

Evaluate retrieval:

python scripts/evaluate_retrieval.py

Test hybrid retrieval:

python scripts/test_hybrid_retrieval.py
Limitations

The current implementation is intentionally scoped for the assessment.

Current limitations include:

The knowledge base is currently focused on TS 23.501.
Retrieval quality depends on the available indexed specifications.
Complex questions spanning many clauses may require query
decomposition.
Figures and diagrams require additional multimodal processing.
The system does not claim mathematically zero hallucinations.
The current evaluation dataset is relatively small.
Future Improvements

Potential production improvements include:

Multi-specification 3GPP knowledge base
Query decomposition for multi-clause questions
Metadata-aware retrieval
Cross-reference expansion
Figure and table extraction
Claim-level citation validation
Larger expert-curated evaluation datasets
Retrieval and generation observability
Latency and cost monitoring
Streaming responses
Production deployment
Authentication and rate limiting
Engineering Philosophy

The system is designed around a simple principle:

Retrieve first, generate second, verify before returning.

The LLM is treated as a reasoning and language-generation component,
not as the source of truth.

For standards-based question answering, the source documentation
remains the authority.
```
