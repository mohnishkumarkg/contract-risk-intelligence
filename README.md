# ContractIQ – AI Contract & Compliance Intelligence Engine

An AI-powered contract intelligence system designed to analyze legal documents, identify potential contractual risks, and detect gaps between contract terms and organizational policies using Retrieval-Augmented Generation (RAG).

## Problem Statement

Organizations manage large volumes of legal documents, including vendor agreements, NDAs, employment contracts, and service agreements.

Manually reviewing these documents is time-consuming and makes it difficult to consistently identify contractual risks, track obligations, retrieve specific clauses, and verify compliance with internal policies.

ContractIQ aims to address these challenges by transforming unstructured legal documents into searchable, explainable, and actionable contractual intelligence.

## Why ContractIQ?

Although enterprise Contract Lifecycle Management (CLM) platforms already provide contract automation and AI-powered analysis, developing ContractIQ offers an opportunity to explore the engineering challenges involved in building reliable contract intelligence systems.

Smaller teams and growing businesses may benefit from focused and adaptable contract analysis capabilities without requiring the complexity of a full-scale enterprise CLM platform.

ContractIQ focuses on the technical challenges behind these capabilities:

- **Evidence-grounded retrieval:** Retrieving contractual provisions that support an answer rather than relying on unsupported LLM responses.
- **Hybrid search:** Combining semantic understanding with keyword matching to improve retrieval of legally significant terms.
- **Explainable risk analysis:** Identifying potentially risky contractual clauses and providing supporting evidence for human review.
- **Policy-specific compliance checks:** Comparing contractual obligations against configurable organizational policies.
- **Retrieval evaluation:** Measuring retrieval relevance, answer faithfulness, and citation correctness instead of assuming generated responses are accurate.

The objective is not to recreate an entire enterprise CLM platform, but to develop a focused contract intelligence engine that demonstrates how modern information retrieval and language-model techniques can address practical document analysis challenges.

## Proposed Solution

ContractIQ aims to provide an intelligent document analysis pipeline that can:

- Process PDF and DOCX contracts.
- Extract and preprocess contractual text.
- Preserve document structure and legal clause boundaries during chunking.
- Retrieve relevant clauses using semantic and keyword-based search.
- Answer natural-language questions with supporting document citations.
- Identify potentially risky contractual clauses.
- Compare contract terms against internal policies.
- Detect meaningful changes between contract versions.

## Key Features

### 1. Document Intelligence

- PDF and DOCX document discovery.
- PDF text extraction.
- Text normalization and preprocessing.
- Page-level metadata preservation.
- Fixed-size and recursive character chunking.
- Legal structure-aware chunking.
- Chunk inspection and experimentation.

### 2. Intelligent Retrieval (Planned)

- Dense vector search.
- BM25 keyword retrieval.
- Hybrid retrieval.
- Cross-encoder reranking.

### 3. Contract Analysis (Planned)

- RAG-based question answering.
- Contractual clause identification.
- Potential risk identification.
- Contract-versus-policy comparison.
- Contract version comparison.
- Evidence-backed responses with source references.

### 4. Evaluation (Planned)

- Precision@K and Recall@K.
- Mean Reciprocal Rank (MRR).
- Answer faithfulness.
- Citation correctness.
- Retrieval and generation performance.

## Technical Architecture

The intended processing pipeline:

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

*The architecture represents the intended end-to-end system. Components are implemented incrementally.*

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| PDF Processing | PyMuPDF |
| DOCX Processing | python-docx |
| Document Processing | Python, pathlib, regular expressions |
| Data Serialization | JSON |
| Chunking | Custom fixed-size, recursive and legal structure-aware implementations |
| Testing | pytest |
| Embeddings | Sentence Transformers (planned) |
| Vector Database | Qdrant (planned) |
| Keyword Retrieval | BM25 (planned) |
| Reranking | Cross-Encoder (planned) |
| AI Architecture | Retrieval-Augmented Generation (planned) |
| Language Models | Open-source / API-based LLMs (planned) |

*The technology stack may evolve as development progresses.*

## Dataset

Initial experimentation uses the **CUAD (Contract Understanding Atticus Dataset)**, a dataset containing legal contracts with annotations for important contractual clauses.

- [CUAD Official Website](https://www.atticusprojectai.org/cuad)
- [CUAD on Hugging Face](https://huggingface.co/datasets/dvgodoy/CUAD_v1_Contract_Understanding_PDF)

Additional public and synthetic contract documents may be used for experimentation and evaluation.

Dataset licenses and usage conditions will be respected.

## Current Development Status

### Completed

**Document Ingestion**
- [x] Project structure and ingestion module setup.
- [x] PDF and DOCX document discovery.
- [x] Directory validation.
- [x] PDF text extraction.
- [x] Document-level processing orchestration.

**Text Preprocessing**
- [x] Page-level text preprocessing pipeline.
- [x] Text normalization and cleaning.
- [x] Preservation of document and page information.
- [x] Preprocessed document serialization into JSON.
- [x] Manual-review metadata handling.

**Document Chunking**
- [x] Fixed-size chunking.
- [x] Fixed-size chunking with overlap.
- [x] Recursive character chunking.
- [x] Separator preservation.
- [x] Chunk-size experiments.
- [x] Overlap-size experiments.
- [x] Legal heading and clause identification.
- [x] Legal structure-aware chunk grouping.
- [x] Oversized legal-unit splitting.
- [x] Source filename and page-number metadata preservation.
- [x] Unit tests for chunking implementations.
- [x] Real-document chunk inspection tool.
- [x] Initial comparison of recursive and legal structure-aware chunking.

### In Progress / Upcoming

**Advanced Chunking**
- [ ] Improve legal heading detection across contract formats.
- [ ] Preserve clauses spanning multiple PDF pages.
- [ ] Improve section and subsection hierarchy preservation.
- [ ] Extract clause identifiers into metadata.
- [ ] Generate content-based stable chunk IDs.
- [ ] Implement parent-child chunking.
- [ ] Complete chunking strategy comparison.
- [ ] Integrate a final chunking pipeline.

**Embeddings and Storage**
- [ ] Evaluate embedding models.
- [ ] Generate document embeddings.
- [ ] Integrate Qdrant vector database.
- [ ] Store chunk text and metadata.

**Retrieval**
- [ ] Implement BM25 keyword retrieval.
- [ ] Implement dense vector retrieval.
- [ ] Implement hybrid retrieval.
- [ ] Implement query transformation.
- [ ] Implement cross-encoder reranking.

**RAG and Contract Intelligence**
- [ ] Implement RAG-based question answering.
- [ ] Add evidence-backed answers and document citations.
- [ ] Implement clause identification.
- [ ] Implement potential risk identification.
- [ ] Implement obligation extraction.
- [ ] Implement contract-policy comparison.
- [ ] Implement contract version comparison.

**Evaluation and Interface**
- [ ] Create a retrieval evaluation dataset.
- [ ] Evaluate retrieval quality using Precision@K, Recall@K and MRR.
- [ ] Evaluate answer faithfulness and citation correctness.
- [ ] Build the Gradio interface.
- [ ] Perform end-to-end testing.

## Project Setup

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd contract-risk-intelligence
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

Install the currently required document-processing and testing libraries:

```bash
pip install pymupdf python-docx pytest
```

Additional dependencies will be introduced as embeddings, vector storage, retrieval and generation components are implemented.

### 4. Run document ingestion tests

```bash
pytest tests/test_ingestion.py -v
```

### 5. Run preprocessing tests

```bash
pytest tests/ -v
```

### 6. Run chunking tests

```bash
pytest tests/test_recursive_chunker.py -v
pytest tests/test_legal_structure_chunker.py -v
```

### 7. Run chunking experiments

```bash
python experiments/experiment_chunk_sizes.py
python experiments/experiment_overlap_sizes.py
python experiments/experiment_legal_chunking.py
```

### 8. Inspect generated legal chunks

```bash
python experiments/inspect_legal_chunks.py
```

*Run commands from the project root. Test filenames should match the actual files in your repository.*

## Project Objective

The goal of ContractIQ is to explore how modern information retrieval and language-model techniques can be combined to build a reliable, explainable, and evidence-grounded contract intelligence system.

The project aims to demonstrate practical applications of document intelligence, hybrid information retrieval, RAG, and policy-based contract analysis.

ContractIQ is intended as a decision-support tool for legal and compliance professionals, not a replacement for qualified legal advice.

## Development Philosophy

Development follows an incremental, experiment-driven approach:

1. Implement individual components.
2. Validate functionality using unit tests.
3. Experiment with alternative approaches and configurations.
4. Inspect outputs using real contract documents.
5. Evaluate retrieval quality before selecting final configurations.
6. Integrate validated components into the complete pipeline.

The emphasis is on understanding engineering trade-offs, reliability, retrieval quality, and evidence-backed outputs.

## Development

This project is currently under active development. Features and architecture are implemented incrementally, with emphasis on practical engineering, reproducibility, testing, and interview-level technical understanding.

## Limitations

- Automated risk identification is intended to support human review, not replace legal professionals.
- Document extraction quality depends on PDF structure and formatting.
- Legal structure detection may require adaptation for different contract formats.
- Retrieval and generated answers will require systematic evaluation before reliability claims can be made.
- Policy comparison depends on the quality and completeness of supplied organizational policies.

## License

To be decided.
