# ContractIQ – AI Contract & Compliance Intelligence Engine

An AI-powered contract intelligence system designed to analyze legal documents, identify potential contractual risks, and detect gaps between contract terms and organizational policies using Retrieval-Augmented Generation (RAG).

## Problem Statement:

Organizations manage large volumes of legal documents, including vendor agreements, NDAs, employment contracts, and service agreements.

Manually reviewing these documents is time-consuming and makes it difficult to consistently identify contractual risks, track obligations, retrieve specific clauses, and verify compliance with internal policies.

ContractIQ aims to simplify this process by transforming unstructured legal documents into searchable, explainable, and actionable contractual intelligence.


## Why ContractIQ?

Although enterprise Contract Lifecycle Management (CLM) platforms already provide contract automation and AI-powered analysis, developing ContractIQ offers an opportunity to explore the underlying engineering challenges involved in building reliable contract intelligence systems.

Many organizations, particularly smaller teams and growing businesses, may not require the complexity or cost of a full-scale enterprise CLM platform. There is also value in having a focused, adaptable system for experimenting with contract analysis, evidence-backed retrieval, and organization-specific policy validation.

ContractIQ focuses on the technical challenges behind these capabilities:

- **Evidence-grounded retrieval:** Retrieving the exact contractual provisions supporting an answer rather than relying on unsupported LLM responses.
- **Hybrid search:** Combining semantic understanding with keyword matching to improve the retrieval of legally significant terms.
- **Explainable risk analysis:** Identifying potential contractual risks and providing supporting evidence for human review.
- **Policy-specific compliance checks:** Comparing contractual obligations against configurable organizational policies.
- **Retrieval evaluation:** Measuring retrieval relevance, answer faithfulness, and citation correctness instead of assuming that generated responses are accurate.

The objective is not to recreate an entire enterprise CLM platform, but to develop a focused contract intelligence engine that demonstrates how modern information retrieval and language-model techniques can address practical document analysis challenges.

## Proposed Solution

ContractIQ aims to provide an intelligent document analysis pipeline that can:

- Process PDF and DOCX contracts.
- Extract and preprocess contractual text.
- Retrieve relevant clauses using semantic and keyword-based search.
- Answer natural-language questions with supporting document citations.
- Identify potentially risky contractual clauses.
- Compare contract terms against internal policies.
- Detect meaningful changes between contract versions.


## Key Features

### Document Intelligence
- PDF and DOCX document ingestion.
- Text extraction and preprocessing.
- Structure-aware document chunking.

### Intelligent Retrieval
- Dense vector search.
- BM25 keyword retrieval.
- Hybrid retrieval.
- Cross-encoder reranking.

### Contract Analysis
- RAG-based question answering.
- Contractual clause identification.
- Potential risk identification.
- Contract-versus-policy comparison.
- Contract version comparison.
- Evidence-backed responses with source references.

### Evaluation
- Precision@K and Recall@K.
- Answer faithfulness.
- Citation correctness.
- Retrieval and generation performance.

## Technical Architecture

Planned processing pipeline:

```text
             Contract Documents
                     |
                     v
             Document Ingestion
                     |
                     v
              Text Extraction
                     |
                     v
            Text Preprocessing
                     |
                     v
             Document Chunking
                     |
                     v
              Text Embeddings
                     |
                     v
              Vector Database
                     |
                     v
             Hybrid Retrieval
                     |
                     v
             Cross-Encoder
                Reranking
                     |
                     v
             LLM + RAG Pipeline
                     |
          +----------+----------+
          |          |          |
          v          v          v
       Contract   Policy     Version
       Analysis  Comparison  Analysis
          |          |          |
          +----------+----------+
                     |
                     v
          Evidence-Backed Results
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Document Processing | pypdf, python-docx |
| Embeddings | Sentence Transformers |
| Vector Database | Qdrant |
| Keyword Retrieval | BM25 |
| Reranking | Cross-Encoder |
| AI Architecture | Retrieval-Augmented Generation (RAG) |
| Language Models | Open-source / API-based LLMs |
| Testing | pytest |

*The planned stack may evolve during development.*

## Current Development Status

- [x] Project structure and ingestion module setup.
- [x] PDF and DOCX document discovery.
- [x] Directory validation.
- [x] PDF text extraction using pypdf.
- [x] DOCX text extraction using python-docx.
- [ ] Text preprocessing and cleaning.
- [ ] Document chunking.
- [ ] Embedding generation.
- [ ] Vector database integration.
- [ ] Hybrid retrieval.
- [ ] Cross-encoder reranking.
- [ ] RAG-based question answering.
- [ ] Contract clause intelligence.
- [ ] Contract-policy comparison.
- [ ] Contract version comparison.
- [ ] Retrieval and generation evaluation.

## Dataset

Initial experimentation uses the CUAD (Contract Understanding Atticus Dataset).

- [CUAD Dataset](https://www.atticusprojectai.org/cuad)
- [CUAD on Hugging Face](https://huggingface.co/datasets/dvgodoy/CUAD_v1_Contract_Understanding_PDF)

Additional public and synthetic contract documents may be used for experimentation and evaluation.

## Project Setup

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd contractiq-ai
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install pypdf python-docx
```

Additional dependencies will be added as development progresses.

### 4. Run document ingestion tests

```bash
python test_ingestion.py
```

### 5. Run document extraction tests

```bash
python test_extraction.py
```

## Project Objective

The goal of ContractIQ is to explore how modern information retrieval and language-model techniques can be combined to build a reliable, explainable, and evidence-grounded contract intelligence system.

This project is intended as a decision-support tool for legal and compliance professionals, not a replacement for qualified legal advice.

## Development

This project is currently under active development. Features and architecture are being implemented incrementally and will be updated as the project evolves.

## License

To be decided.
