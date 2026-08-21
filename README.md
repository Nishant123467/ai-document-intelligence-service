# AI Document Intelligence Service

An AI-powered Document Intelligence Service built with **FastAPI**, **SQLAlchemy**, **Sentence Transformers**, **FAISS**, and **OpenAI**.

The application allows users to upload and manage documents, automatically process them using AI, generate embeddings and metadata, perform semantic search, and discover related documents.

---

## Table of Contents

- [Project Overview](#project-overview)

- [Key Features](#key-features)

- [Technology Stack](#technology-stack)

- [Architecture Overview](#architecture-overview)

- [Architecture Diagram](#architecture-diagram)

- [Project Structure](#project-structure)

- [Project Setup](#project-setup)

- [Environment Configuration](#environment-configuration)

- [Running the Application](#running-the-application)

- [API Documentation](#api-documentation)

  - [Health Check](#1-health-check)

  - [Upload Document](#2-upload-document)

  - [Create Document](#3-create-document)

  - [Get Document](#4-get-document)

  - [Update Document](#5-update-document)

  - [Delete Document](#6-delete-document)

  - [List Documents](#7-list-documents)

  - [Semantic Search](#8-semantic-search)

  - [Related Documents](#9-related-documents)

- [AI Processing Pipeline](#ai-processing-pipeline)

- [Semantic Search Flow](#semantic-search-flow)

- [Error Handling and Resilience](#error-handling-and-resilience)

- [Logging and Monitoring](#logging-and-monitoring)

- [Design Decisions](#design-decisions)

- [Assumptions](#assumptions)

- [Limitations](#limitations)

- [Future Improvements](#future-improvements)

- [Docker Support](#docker-support)

- [Git Workflow](#git-workflow)

- [Testing](#testing)

- [Security Considerations](#security-considerations)

- [Performance Considerations](#performance-considerations)

- [Module Completion](#module-completion)

- [Conclusion](#conclusion)

---

# Project Overview

The **AI Document Intelligence Service** is a backend application designed to process and search large collections of documents.

The system provides:

1. Document upload and management.

2. Document validation.

3. Text extraction.

4. Content hashing and duplicate detection.

5. Document chunking.

6. Embedding generation.

7. Vector storage using FAISS.

8. AI-generated summaries.

9. AI-based document categorization.

10. Rule-based fallback for AI categorization.

11. Semantic document search.

12. Similarity scoring.

13. AI-generated relevance explanations.

14. Related document recommendations.

15. Health monitoring.

16. Retry and timeout handling for AI services.

17. Structured logging and latency monitoring.

The architecture separates API, business logic, data access, vector search, and AI responsibilities to make the application easier to maintain and extend.

---

# Key Features

## Document Management

The application supports:

- Upload document

- Create document

- Retrieve document

- Update document metadata

- Delete document

- List documents

- Pagination

- Duplicate document detection

- Document status tracking

Supported document status values include:

```text

PROCESSING

PROCESSED

FAILED

```

## AI Processing

When a document is uploaded, the application:

1. Validates the document.

2. Extracts text.

3. Detects exact duplicates using SHA-256.

4. Splits the document into chunks.

5. Generates embeddings using Sentence Transformers.

6. Stores embeddings in FAISS.

7. Generates an AI summary.

8. Assigns an AI-generated category.

9. Uses a rule-based category fallback when AI categorization is unavailable.

10. Saves generated metadata.

11. Updates the document status.

## Semantic Search

The search API:

- Accepts a natural-language query.

- Generates a query embedding.

- Performs semantic similarity search using FAISS.

- Retrieves matching chunks and documents.

- Removes duplicate documents.

- Returns the top relevant documents.

- Returns similarity scores.

- Generates a concise relevance explanation.

## Related Documents

The related-document API finds documents that are semantically similar to a selected document and returns:

- Document ID

- Document title

- Similarity score

- Reason for recommendation

## Resilience

The AI service includes:

- Request timeout handling

- Retry logic

- Exponential backoff

- Connection failure handling

- Rate-limit handling

- Internal server error handling

- AI categorization fallback

---

# Technology Stack

| Technology | Purpose |

|---|---|

| Python 3.11+ | Programming language |

| FastAPI | REST API framework |

| SQLAlchemy | ORM and database access |

| Pydantic | Request/response validation |

| SQLite / PostgreSQL | Persistent database |

| Sentence Transformers | Text embeddings |

| FAISS | Vector similarity search |

| OpenAI | AI summary, classification, and RAG generation |

| Uvicorn | ASGI application server |

| Docker | Containerization |

| Git | Version control |

---

# Architecture Overview

The application follows a layered architecture.

```text

                         CLIENT

                           |

                           v

                 +-------------------+

                 |     API Layer     |

                 |     FastAPI       |

                 +---------+---------+

                           |

                           v

                 +-------------------+

                 |   Service Layer   |

                 |                   |

                 | DocumentService   |

                 | RAGService        |

                 | VectorService     |

                 | LLMService        |

                 | ChunkingService   |

                 +----+---------+----+

                      |         |

             +--------+         +---------+

             |                            |

             v                            v

    +-------------------+        +-------------------+

    | Repository Layer  |        |  Vector Database  |

    |                   |        |       FAISS       |

    | DocumentRepository|        |                   |

    | ChunkRepository   |        |    Embeddings     |

    +---------+---------+        +-------------------+

              |

              v

    +-------------------+

    |     Database      |

    | SQLite/PostgreSQL |

    +-------------------+

                      |

                      v

             +-------------------+

             |    AI Service     |

             |     OpenAI        |

             +-------------------+

```

The main architectural layers are:

**API Layer → Service Layer → Repository Layer → Database**

The service layer also communicates with:

- Vector Database / FAISS

- AI Service / OpenAI

This separation keeps HTTP handling, business logic, persistence, vector search, and AI operations independent.

---

# Architecture Diagram

## API Layer

Responsible for:

- Receiving HTTP requests.

- Validating request data.

- Calling the appropriate service.

- Returning HTTP responses.

- Handling API-level exceptions.

Examples:

```text

app/api/documents.py

app/api/search.py

app/api/health.py

```

## Service Layer

Contains the application's business logic.

Examples:

```text

DocumentService

RAGService

VectorService

EmbeddingService

LLMService

ChunkingService

FileService

```

The service layer coordinates multiple components and keeps business logic out of API endpoints.

## Repository Layer

Responsible for database operations.

Examples:

```text

DocumentRepository

DocumentChunkRepository

```

The repository layer abstracts SQLAlchemy database operations from the business logic.

## Database

Stores persistent application data such as:

- Document metadata

- Document content

- Document chunks

- Status

- Category

- Summary

- Upload timestamp

- Content hash

SQLite can be used for local development.

PostgreSQL is recommended for production.

## Vector Database

FAISS is used to store and search document embeddings.

```text

Embedding

    |

    v

FAISS Index

    |

    v

Similarity Search

    |

    v

Top-K Results

```

## AI Service

The AI service uses OpenAI for:

- Document summarization

- Document categorization

- Relevance explanation

- RAG answer generation

The service also implements:

- Timeout handling

- Retry logic

- Exponential backoff

- Error handling

---

# Project Structure

```text

tech_asssiment/

│

├── app/

│   │

│   ├── __init__.py

│   ├── main.py

│   │

│   ├── api/

│   │   ├── __init__.py

│   │   ├── documents.py

│   │   ├── search.py

│   │   └── health.py

│   │

│   ├── core/

│   │   ├── __init__.py

│   │   ├── exceptions.py

│   │   └── logging_config.py

│   │

│   ├── db/

│   │   ├── __init__.py

│   │   └── database.py

│   │

│   ├── models/

│   │   ├── __init__.py

│   │   ├── document.py

│   │   ├── document_chunk.py

│   │   └── document_status.py

│   │

│   ├── repositories/

│   │   ├── __init__.py

│   │   ├── document_repository.py

│   │   └── document_chunk_repository.py

│   │

│   ├── schemas/

│   │   ├── __init__.py

│   │   ├── document.py

│   │   └── search.py

│   │

│   └── services/

│       ├── __init__.py

│       ├── document_service.py

│       ├── embedding_service.py

│       ├── vector_service.py

│       ├── vector_store.py

│       ├── chunking_service.py

│       ├── file_service.py

│       ├── llm_service.py

│       └── rag_service.py

│

├── tests/

│   ├── __init__.py

│   ├── test_documents.py

│   ├── test_search.py

│   └── test_health.py

│

├── data/

│   └── faiss/

│

├── .env

├── .gitignore

├── Dockerfile

├── docker-compose.yml

├── requirements.txt

└── README.md

```

---

# Project Setup

## 1. Clone the Repository

```bash

git clone <repository-url>

```

Navigate into the project:

```bash

cd tech_asssiment

```

## 2. Create a Virtual Environment

### Windows

```powershell

python -m venv venv

```

Activate the environment:

```powershell

venv\Scripts\Activate.ps1

```

### Linux/macOS

```bash

python3 -m venv venv

source venv/bin/activate

```

## 3. Install Dependencies

```bash

pip install -r requirements.txt

```

## 4. Configure Environment Variables

Create a `.env` file in the project root.

Example:

```env

OPENAI_API_KEY=your_openai_api_key

DATABASE_URL=sqlite:///./documents.db

```

Do not commit `.env` to Git.

Add it to `.gitignore`:

```text

.env

venv/

__pycache__/

*.pyc

```

---

# Running the Application

Start the FastAPI application using:

```bash

uvicorn app.main:app --reload

```

The application will be available at:

```text

http://127.0.0.1:8000

```

Swagger UI:

```text

http://127.0.0.1:8000/docs

```

OpenAPI specification:

```text

http://127.0.0.1:8000/openapi.json

```

---

# API Documentation

## 1. Health Check

### Endpoint

```http

GET /health

```

### Purpose

Checks the health of the application components.

The endpoint can report:

- Database status

- AI service status

- Vector database status

- API uptime

### Example

```bash

curl http://127.0.0.1:8000/health

```

### Example Response

```json

{

  "status": "healthy",

  "database": "healthy",

  "ai_service": "healthy",

  "vector_database": "healthy",

  "uptime": 123.45

}

```

---

## 2. Upload Document

### Endpoint

```http

POST /documents/upload

```

### Purpose

Uploads a document and starts the document processing pipeline.

### Processing Flow

```text

Upload

  |

  v

Validate

  |

  v

Extract Text

  |

  v

Duplicate Check

  |

  v

Store Document

  |

  v

Chunk Document

  |

  v

Generate Embeddings

  |

  v

Store Vectors

  |

  v

Generate Summary

  |

  v

Generate Category

  |

  v

PROCESSED

```

### Example

```bash

curl -X POST \

  http://127.0.0.1:8000/documents/upload \

  -H "accept: application/json" \

  -H "Content-Type: multipart/form-data" \

  -F "file=@sample.txt"

```

---

## 3. Create Document

### Endpoint

```http

POST /documents

```

### Request

```json

{

  "title": "Diabetes Report",

  "category": "Medical",

  "description": "Patient medical report",

  "content": "Patient has Type 2 diabetes and elevated blood glucose levels."

}

```

### Example Response

```json

{

  "id": 1,

  "title": "Diabetes Report",

  "category": "Medical",

  "description": "Patient medical report",

  "content": "Patient has Type 2 diabetes and elevated blood glucose levels.",

  "summary": "The patient has Type 2 diabetes with elevated blood glucose levels.",

  "status": "PROCESSED"

}

```

---

## 4. Get Document

### Endpoint

```http

GET /documents/{id}

```

### Example

```bash

curl http://127.0.0.1:8000/documents/1

```

### Purpose

Retrieves a document and its metadata.

---

## 5. Update Document

### Endpoint

```http

PUT /documents/{id}

```

### Example Request

```json

{

  "title": "Updated Diabetes Report",

  "description": "Updated patient report"

}

```

If document content is changed, the application reprocesses the document.

### Reprocessing Flow

```text

New Content

    |

    v

Generate Hash

    |

    v

Duplicate Check

    |

    v

Remove Old Chunks/Vectors

    |

    v

Create New Chunks

    |

    v

Generate New Embeddings

    |

    v

Generate Summary

    |

    v

Generate Category

```

---

## 6. Delete Document

### Endpoint

```http

DELETE /documents/{id}

```

### Example

```bash

curl -X DELETE \

  http://127.0.0.1:8000/documents/1

```

The service removes:

- Document

- Document chunks

- Associated vector entries

---

## 7. List Documents

### Endpoint

```http

GET /documents

```

### Query Parameters

| Parameter | Description | Example |

|---|---|---|

| `page` | Page number | `1` |

| `limit` | Number of records per page | `20` |

### Example

```text

GET /documents?page=1&limit=20

```

```bash

curl "http://127.0.0.1:8000/documents?page=1&limit=20"

```

Pagination prevents returning a large number of documents in a single request.

---

## 8. Semantic Search

### Endpoint

```http

POST /documents/search

```

### Request

```json

{

  "query": "Patient diagnosed with diabetes and hypertension",

  "top_k": 5

}

```

### Example

```bash

curl -X POST \

  http://127.0.0.1:8000/documents/search \

  -H "accept: application/json" \

  -H "Content-Type: application/json" \

  -d "{\"query\":\"Patient diagnosed with diabetes and hypertension\",\"top_k\":5}"

```

### Search Flow

```text

User Query

    |

    v

Query Embedding

    |

    v

FAISS Similarity Search

    |

    v

Retrieve Matching Chunks

    |

    v

Retrieve Documents

    |

    v

Remove Duplicate Documents

    |

    v

Rank by Similarity

    |

    v

Top 5 Documents

    |

    v

Generate Relevance Reason

    |

    v

Return Results

```

### Example Response

```json

{

  "question": "Patient diagnosed with diabetes and hypertension",

  "answer": "Relevant documents were found.",

  "sources": [

    {

      "document_id": 5,

      "document_title": "Diabetes Test",

      "chunk_id": 5,

      "score": 0.4279,

      "reason": "The document contains information about Type 2 diabetes and elevated blood glucose."

    },

    {

      "document_id": 4,

      "document_title": "Diabetes Lab Report",

      "chunk_id": 4,

      "score": 0.3691,

      "reason": "The report contains laboratory information related to diabetes."

    }

  ]

}

```

### Similarity Score

The similarity score indicates how closely the document or chunk embedding matches the query embedding.

Higher similarity generally indicates stronger semantic relevance.

---

## 9. Related Documents

### Endpoint

```http

GET /documents/{id}/related

```

### Example

```bash

curl http://127.0.0.1:8000/documents/1/related

```

### Purpose

Finds documents that are semantically similar to the selected document.

### Example Response

```json

{

  "document_id": 1,

  "related_documents": [

    {

      "document_id": 4,

      "document_title": "Diabetes Lab Report",

      "score": 0.82,

      "reason": "This document contains information semantically similar to the selected document."

    }

  ]

}

```

---

# AI Processing Pipeline

The document processing pipeline consists of several stages.

## Step 1 — Validation

The application validates:

- File existence

- File type

- File content

- Empty content

Invalid documents are rejected.

## Step 2 — Text Extraction

The uploaded document is converted into text.

The extracted text becomes the source for:

- Chunking

- Embeddings

- Summary

- Classification

## Step 3 — Duplicate Detection

A SHA-256 hash is generated from document content.

```text

Document Content

       |

       v

     SHA-256

       |

       v

 Content Hash

```

If another document has the same hash, the upload is rejected as a duplicate.

## Step 4 — Chunking

Large documents are divided into smaller chunks.

```text

Large Document

      |

      +---- Chunk 1

      |

      +---- Chunk 2

      |

      +---- Chunk 3

      |

      +---- Chunk 4

```

Chunking improves semantic retrieval because searches can identify relevant sections instead of retrieving an entire large document.

## Step 5 — Embedding Generation

Each chunk is converted into a numerical vector using Sentence Transformers.

```text

Text

 |

 v

Sentence Transformer

 |

 v

Embedding Vector

```

Example:

```text

"Patient has diabetes"

          |

          v

[0.21, -0.43, 0.71, ...]

```

## Step 6 — Vector Storage

The generated embeddings are stored in FAISS.

FAISS allows efficient similarity search over large numbers of vectors.

## Step 7 — AI Summary

The document content is sent to the AI service to generate a concise summary.

## Step 8 — AI Category

The AI service classifies the document into one of the supported categories:

```text

Clinical

Lab Report

Prescription

Medical

Other

```

If the AI service is unavailable, a rule-based fallback can be used.

---

# Semantic Search Flow

Semantic search does not simply search for exact keywords.

Instead:

```text

User Query

     |

     v

Query Embedding

     |

     v

FAISS

     |

     v

Nearest Vectors

     |

     v

Matching Chunks

     |

     v

Documents

     |

     v

Similarity Ranking

     |

     v

Top-K Results

```

For example, the query:

```text

"What condition causes high blood sugar?"

```

may retrieve a document containing:

```text

"Patient has Type 2 diabetes and elevated glucose levels."

```

even if the exact words from the query are not present.

---

Multi-Step Agent

The project also includes a Multi-Step Problem Solver Agent that extends the document intelligence system into an agentic workflow.

The agent accepts a natural-language question through a dedicated API endpoint and decides which tools are required to answer it. The current implementation demonstrates two complementary tools:

document_search — searches the user's uploaded documents using semantic retrieval/RAG.

web_search — searches public internet information for current or external knowledge.

The agent then combines the tool results and generates a final answer with a visible execution trail.

Agent API

Endpoint

POST /agent/ask

Example request

POST /agent/ask?question=What does my diabetes report say and what are the latest diabetes treatment developments?

Why a dedicated agent API?

The existing /documents/search endpoint performs only document retrieval. The agent endpoint is different: it accepts a broader question, decides whether the question requires uploaded-document knowledge, public web knowledge, or both, executes the selected tools, and synthesizes the final response.

Agent Architecture

                         USER QUESTION
                               |
                               v
                     +-------------------+
                     |   POST /agent/ask |
                     +---------+---------+
                               |
                               v
                     +-------------------+
                     |   AgentService    |
                     |  Tool Selection   |
                     +---------+---------+
                               |
                 +-------------+-------------+
                 |                           |
                 v                           v
       +-------------------+       +-------------------+
       | document_search   |       |    web_search     |
       |                   |       |                   |
       | SentenceTransform |       | DDGS/Search APIs  |
       | FAISS + DB        |       | Public internet   |
       +---------+---------+       +---------+---------+
                 |                           |
                 +-------------+-------------+
                               |
                               v
                     +-------------------+
                     | Result Synthesis  |
                     | OpenAI Responses  |
                     +---------+---------+
                               |
                               v
                     +-------------------+
                     | Final Answer +    |
                     | Tools + Steps +   |
                     | Sources            |
                     +-------------------+

Multi-Step Problem-Solving Flow

For a question such as:

What does my diabetes report say and what are the latest diabetes treatment developments?

the agent performs the following observable steps:

Step 1: Understand the user question
        |
        v
Step 2: Select document_search
        |
        v
Step 3: Retrieve relevant uploaded documents
        |
        v
Step 4: Select web_search
        |
        v
Step 5: Retrieve current public information
        |
        v
Step 6: Synthesize both result sets
        |
        v
Step 7: Return final answer + execution trail + sources

This satisfies the multi-step requirement because the agent does not simply call one fixed function. It uses the question to determine the required information sources and combines their outputs.

Tool 1 — document_search

document_search is backed by the existing RAG pipeline.

User question
     |
     v
Query embedding
     |
     v
FAISS similarity search
     |
     v
Matching chunks
     |
     v
Database document retrieval
     |
     v
Top relevant documents

This tool uses the application's own data. The uploaded documents and their metadata are stored in the application database, while embeddings are stored in FAISS.

For example, a question about a diabetes report can retrieve documents such as Diabetes Lab Report and Diabetes Test.

Tool 2 — web_search

web_search is used when the question requires current or public information that is not expected to exist in the uploaded-document database.

Search query
     |
     v
Web search service
     |
     v
Public search engines / web sources
     |
     v
Search results
     |
     v
Titles + URLs + snippets

For example, a question about the latest diabetes treatment developments is routed to web_search because current public information is required.

The web search tool does not search the application's SQLite/PostgreSQL document database. It searches external/public web information.

Tool Selection Examples

User question

Tool selected

Reason

What does my diabetes report say?

document_search

Information is expected in uploaded documents.

Who is the Prime Minister of India?

web_search

Current public information is required.

What does my diabetes report say and what are the latest diabetes treatment developments?

document_search + web_search

The question contains both private document knowledge and current public knowledge.

Execution Trail

The API returns an explicit execution trail so an evaluator can see what the system did, without exposing hidden chain-of-thought.

Example:

{
  "tools_used": [
    "document_search",
    "web_search"
  ],
  "steps": [
    {
      "step": 1,
      "tool": "document_search",
      "arguments": {
        "question": "Summarize the user's diabetes report"
      }
    },
    {
      "step": 2,
      "tool": "web_search",
      "arguments": {
        "query": "latest diabetes treatment developments 2026"
      }
    }
  ]
}

The trail is an operational trace, not the model's private chain-of-thought. It records tool calls, arguments, results metadata, and processing steps that are useful for debugging and evaluation.

Final Answer Synthesis

After the tools complete, the agent sends the collected results to the LLM for synthesis.

Document results
      +
Web results
      |
      v
OpenAI Responses API
      |
      v
Grounded final answer
      |
      +---- Sources
      +---- Tools used
      +---- Execution steps
      +---- Processing time

The final response therefore contains both the answer and evidence about how the answer was produced.

Example Agent Response

{
  "question": "What does my diabetes report say and what are the latest diabetes treatment developments?",
  "answer": "According to the uploaded documents ... Recent public information indicates ...",
  "tools_used": [
    "document_search",
    "web_search"
  ],
  "steps": [
    {
      "step": 1,
      "tool": "document_search"
    },
    {
      "step": 2,
      "tool": "web_search"
    }
  ],
  "sources": [
    {
      "source_type": "document",
      "document_title": "Diabetes Lab Report"
    },
    {
      "type": "web",
      "title": "Public web source"
    }
  ],
  "processing_time": 39.81
}

Interview / Live Demo Flow

For the 10–15 minute presentation, the recommended walkthrough is:

1. Problem — 1 minute

Explain that a normal RAG endpoint is good for uploaded documents, but users may ask questions that require both private document knowledge and current public information.

2. Solution — 1 minute

Explain that you built a small agent that dynamically chooses tools and combines their results.

3. Architecture — 2 minutes

Show:

FastAPI
   |
   v
Agent API
   |
   v
AgentService
  /   \
 /     \
document  web
 search   search
  \       /
   \     /
    v   v
   Result Synthesis
        |
        v
   Final Answer

4. Live Demo — 4 to 5 minutes

Use these questions:

Demo 1 — document-only

What does my diabetes report say?

Expected tool:

document_search

Demo 2 — web-only

Who is the Prime Minister of India?

Expected tool:

web_search

Demo 3 — multi-step

What does my diabetes report say and what are the latest diabetes treatment developments?

Expected tools:

document_search
web_search

Show the tools_used, steps, sources, and final answer in the response.

5. Technical Decisions — 2 minutes

Explain:

FastAPI for the REST API.

AgentService for orchestration.

Sentence Transformers for semantic embeddings.

FAISS for local vector retrieval.

SQLAlchemy/database for document metadata and content.

Web search for current public information.

OpenAI Responses API for tool selection and final synthesis.

Structured logging for request/tool/latency visibility.

6. Limitations and Next Steps — 1 to 2 minutes

Be transparent about current limitations:

Web search depends on external search providers and can encounter rate limits.

FAISS is appropriate for the current local/demo scale but should be replaced or supplemented by a production vector database at larger scale.

Agent execution is currently synchronous, so complex requests can have higher latency.

Authentication and user-level document access control are not yet implemented.

The agent currently has a small tool set; more tools can be added later.

Tool selection and answer quality depend partly on the LLM and retrieved evidence.

Potential next improvements:

Add calculator/code-execution tools.

Add a dedicated planner step for more complex tasks.

Add parallel tool execution when steps are independent.

Add tool timeouts and fallback search providers.

Add evaluation datasets and automated agent/tool-selection tests.

Add authentication, authorization, and per-user document isolation.

Add production observability with metrics and tracing.

Why This Meets Option B

The implementation demonstrates the requested Multi-Step Problem Solver pattern:

Requirement

Implementation

Break a complex question into steps

Agent determines required information sources and executes tool steps.

Use at least two tools

document_search + web_search.

Reach a final answer

OpenAI-based synthesis combines tool results.

Show reasoning trail

API returns observable steps, tools, arguments, sources, and timing.

Live demo

POST /agent/ask is available through FastAPI/Swagger.

Explain technical choices

Architecture, tool responsibilities, and design decisions are documented.

Explain failures

Logging, retry handling, external search failures, and limitations are documented.

Important: The execution trail shows the agent's observable actions and tool calls. It does not expose private model chain-of-thought.

# Error Handling and Resilience

The application is designed to remain stable when external services fail.

## AI Timeout

The OpenAI client uses a request timeout.

Example configuration:

```python

self.timeout = 30.0

```

This prevents the application from waiting indefinitely for an AI response.

## AI Retry

The AI service implements retry logic.

Configuration:

```python

self.max_retries = 3

self.retry_delay = 2

```

The retry delay uses exponential backoff:

```text

Attempt 1

   |

   v

Wait 2 seconds

   |

   v

Attempt 2

   |

   v

Wait 4 seconds

   |

   v

Attempt 3

```

The service handles errors such as:

- Timeout

- Connection failure

- Rate limit

- Internal server error

## AI Category Fallback

If AI categorization fails, the application can use rule-based classification.

Example:

```text

Document contains:

"blood glucose"

"HbA1c"

"laboratory"

        |

        v

Category = Lab Report

```

Example rules:

```text

"prescription" or "dosage"

        -> Prescription

"blood test" or "HbA1c" or "laboratory"

        -> Lab Report

"diagnosis" or "patient history"

        -> Clinical

"medical" or "disease"

        -> Medical

otherwise

        -> Other

```

This ensures document processing can continue even when the AI provider is temporarily unavailable.

---

# Document Status Handling

Documents move through different processing states.

```text

                 +-------------+

                 |  PROCESSING |

                 +------+------+

                        |

             +----------+----------+

             |                     |

             v                     v

      +-------------+       +-------------+

      |  PROCESSED  |       |    FAILED   |

      +-------------+       +-------------+

```

## PROCESSING

The document has been stored and AI/vector processing is in progress.

## PROCESSED

All required processing completed successfully.

## FAILED

One or more processing steps failed.

---

# Logging and Monitoring

The application uses structured logging for important operations.

Examples include:

- Document processing started

- Document chunking completed

- Embedding generation completed

- AI summary generation completed

- AI category generation completed

- AI processing completed

- FAISS search completed

- Search latency

- Database operation failures

- AI service failures

## Search Latency

Search latency measures the total time required to process a search request.

Conceptually:

```text

Request Start

     |

     +-- Query Embedding

     |

     +-- FAISS Search

     |

     +-- Database Retrieval

     |

     +-- Relevance Generation

     |

     +-- LLM Answer

     |

     v

Request Complete

```

The application records the total duration using:

```python

time.perf_counter()

```

Example log:

```text

Search completed | sources=4 | latency=2.3412s

```

## AI Processing Duration

AI processing duration is also measured.

Tracked timings include:

- AI summary duration

- AI category duration

- Total AI processing duration

Example:

```text

AI processing completed |

document_id=5 |

summary_duration=1.4231s |

category_duration=1.2174s |

total_duration=2.6405s

```

---

# Design Decisions

## 1. FastAPI

FastAPI was selected because it provides:

- High performance

- Automatic OpenAPI documentation

- Pydantic validation

- Async support

- Easy API development

## 2. Service Layer

Business logic is kept inside services instead of API routes.

For example:

```text

API

 |

 v

DocumentService

 |

 +---- Repository

 |

 +---- VectorService

 |

 +---- LLMService

```

This improves maintainability and testability.

## 3. Repository Pattern

Database operations are isolated in repositories.

```text

DocumentService

      |

      v

DocumentRepository

      |

      v

SQLAlchemy

      |

      v

Database

```

This prevents database-specific logic from being spread throughout the application.

## 4. FAISS

FAISS is used for vector similarity search because it is:

- Fast

- Lightweight

- Open source

- Suitable for local development

- Efficient for nearest-neighbor search

For very large production systems, a dedicated vector database can be considered.

## 5. Sentence Transformers

Sentence Transformers are used because they generate semantic embeddings that can represent the meaning of text.

This enables semantic search instead of only keyword matching.

## 6. Content Hashing

SHA-256 is used to detect exact duplicate documents.

This avoids processing the same document multiple times.

## 7. Retry with Exponential Backoff

AI API calls may fail because of:

- Network issues

- Rate limits

- Temporary provider failures

- Timeouts

Retry with exponential backoff provides resilience without immediately failing the entire operation.

## 8. Structured Logging

Structured logs make it easier to monitor:

- Processing duration

- Search latency

- AI failures

- Database failures

- Request processing time

---

# Assumptions

The application currently makes the following assumptions:

1. Documents contain extractable text.

2. Documents are primarily text-based.

3. Sentence Transformer embeddings are suitable for the application's semantic search requirements.

4. FAISS is sufficient for the current deployment size.

5. OpenAI API credentials are configured through environment variables.

6. AI-generated summaries and classifications are advisory metadata.

7. The application does not modify the original document content.

8. Document IDs are unique database identifiers.

9. SHA-256 content hashing is sufficient for exact duplicate detection.

10. A maximum of five search results is returned by default.

11. The application currently runs synchronously for document AI processing.

12. SQLite is suitable for local development and testing.

---

# Limitations

## 1. Synchronous AI Processing

Document processing currently occurs during the request lifecycle.

For large documents or slow AI responses, the upload request may take longer.

## 2. FAISS Persistence and Scaling

FAISS is suitable for local and moderate-scale workloads, but a distributed vector database may be more appropriate for very large production environments.

## 3. Exact Duplicate Detection

SHA-256 detects exact content duplicates.

It does not detect semantically identical documents with slightly different wording.

For example:

```text

"Patient has diabetes."

```

and

```text

"The patient was diagnosed with diabetes."

```

are not exact duplicates.

## 4. AI Dependency

Some functionality depends on the availability of the OpenAI API.

Retry and fallback mechanisms reduce the impact of failures but cannot completely remove the dependency.

## 5. Rule-Based Category Classification

The fallback category classifier is less sophisticated than an AI classifier.

It may incorrectly classify documents when terminology is ambiguous.

## 6. No Authentication

Authentication and authorization are not currently implemented.

The API should be protected before production deployment.

## 7. No Advanced Access Control

There is currently no:

- User-level permission system

- Role-based access control

- Document ownership model

- Tenant isolation

## 8. Limited Document Formats

Document extraction depends on the supported file types implemented by the file service.

Additional parsers may be required for:

- PDF

- DOCX

- Scanned documents

- Images

- OCR

---

# Future Improvements

## 1. Asynchronous Processing

Move AI processing into a background job system.

Possible architecture:

```text

Upload

   |

   v

API

   |

   v

Message Queue

   |

   v

Worker

   |

   +---- Embeddings

   |

   +---- Summary

   |

   +---- Classification

```

Possible technologies:

- Celery

- Redis

- RabbitMQ

- Kafka

## 2. Production Vector Database

Replace or supplement FAISS with:

- PostgreSQL + pgvector

- Qdrant

- Milvus

- Pinecone

- Weaviate

This would provide better persistence and scalability for large deployments.

## 3. Hybrid Search

Combine:

```text

Keyword Search

      +

Semantic Search

      |

      v

Hybrid Ranking

```

This can improve retrieval accuracy when exact terminology is important.

## 4. Reranking

Add a reranking model after initial vector retrieval.

```text

Query

 |

 v

FAISS Top 20

 |

 v

Reranker

 |

 v

Top 5

```

This can improve relevance.

## 5. Better AI Fallback

The rule-based fallback can be improved using:

- Keyword scoring

- TF-IDF

- Lightweight local classifier

- Previously classified document patterns

## 6. Authentication and Authorization

Implement:

- JWT authentication

- Role-based access control

- User ownership

- API keys

- Permission checks

## 7. Observability

Add production monitoring using:

- Prometheus

- Grafana

- OpenTelemetry

- Centralized logging

Metrics could include:

- Request count

- Request latency

- AI latency

- Embedding latency

- FAISS latency

- Database latency

- AI failure rate

- Search success rate

## 8. Automated Testing

Increase test coverage with:

- Unit tests

- Integration tests

- API tests

- Repository tests

- Mock AI tests

- Vector search tests

- Failure scenario tests

## 9. Caching

Cache frequently requested:

- Query embeddings

- Document embeddings

- AI responses

- Frequently accessed documents

This can reduce latency and API costs.

## 10. Document Versioning

Maintain document versions instead of overwriting previous content.

Example:

```text

Document v1

Document v2

Document v3

```

---

# Docker Support

The application can be containerized using Docker.

## Build the Image

```bash

docker build -t ai-document-service .

```

## Run the Container

```bash

docker run -p 8000:8000 ai-document-service

```

If Docker Compose is configured:

```bash

docker compose up --build

```

The API can then be accessed at:

```text

http://localhost:8000

```

Swagger UI:

```text

http://localhost:8000/docs

```

---

# Git Workflow

Recommended Git workflow:

```text

main

 |

 +---- feature/document-management

 |

 +---- feature/semantic-search

 |

 +---- feature/ai-processing

 |

 +---- feature/related-documents

```

Before committing:

```bash

git status

```

Run syntax checks:

```bash

python -m py_compile app/services/document_service.py

python -m py_compile app/services/rag_service.py

```

Test imports:

```bash

python -c "from app.services.document_service import DocumentService; print('DocumentService import successful')"

python -c "from app.services.rag_service import RAGService; print('RAGService import successful')"

```

Commit changes:

```bash

git add .

git commit -m "Implement AI document intelligence service"

```

---

# Testing

## Syntax Validation

Compile individual files:

```bash

python -m py_compile app/main.py

python -m py_compile app/services/document_service.py

python -m py_compile app/services/rag_service.py

```

## Import Validation

```bash

python -c "from app.services.document_service import DocumentService; print('DocumentService import successful')"

```

```bash

python -c "from app.services.rag_service import RAGService; print('RAGService import successful')"

```

## Start Application

```bash

uvicorn app.main:app --reload

```

## Swagger Testing

Open:

```text

http://127.0.0.1:8000/docs

```

Use Swagger UI to test:

```text

GET    /health

POST   /documents

POST   /documents/upload

GET    /documents

GET    /documents/{id}

PUT    /documents/{id}

DELETE /documents/{id}

POST   /documents/search

GET    /documents/{id}/related

```

---

# End-to-End Example

A typical document lifecycle looks like this:

```text

                 USER

                   |

                   v

             Upload Document

                   |

                   v

          +-------------------+

          |   API Layer       |

          +---------+---------+

                    |

                    v

          +-------------------+

          | Document Service  |

          +---------+---------+

                    |

          +---------+---------+

          |                   |

          v                   v

      Database            File Service

                              |

                              v

                         Extract Text

                              |

                              v

                          Chunking

                              |

                              v

                      Embedding Service

                              |

                              v

                            FAISS

                              |

                              v

                         LLM Service

                         /         \

                        /           \

                   Summary       Category

                        \           /

                         \         /

                          v       v

                       Metadata

                           |

                           v

                       PROCESSED

```

---

# Search Example

User asks:

```text

Patient diagnosed with diabetes and hypertension

```

The application performs:

```text

Question

   |

   v

Sentence Transformer

   |

   v

Query Embedding

   |

   v

FAISS

   |

   v

Top Candidate Chunks

   |

   v

Database

   |

   v

Unique Documents

   |

   v

Similarity Ranking

   |

   v

Top 5 Documents

   |

   v

LLM Relevance Explanation

   |

   v

API Response

```

---

# Security Considerations

Before production deployment, the following should be implemented:

- API authentication

- Authorization

- HTTPS

- Secure secret management

- Input validation

- File size limits

- File type validation

- Rate limiting

- Request logging

- Sensitive data protection

- Database access controls

- Secure Docker configuration

For healthcare-related documents, additional privacy and regulatory requirements may apply depending on the deployment environment and jurisdiction.

---

# Performance Considerations

The application measures important processing stages using `time.perf_counter()`.

Important performance metrics include:

- API request latency

- Document processing duration

- Embedding generation duration

- FAISS search duration

- Database retrieval duration

- AI summary duration

- AI category duration

- AI answer generation duration

- Total RAG search latency

This allows bottlenecks to be identified and optimized.

---

# Module Completion

The project is organized into the following functional modules:

| Module | Description | Status |

|---|---|---|

| Module 1 | Document Management | Completed |

| Module 2 | AI Processing Pipeline | Completed |

| Module 3 | Semantic Search | Completed |

| Module 4 | Related Documents | Implemented |

| Module 5 | Health Endpoint | Implemented |

---

# Conclusion

The **AI Document Intelligence Service** provides a complete backend foundation for intelligent document management and semantic retrieval.

The system combines:

```text

FastAPI

   +

SQLAlchemy

   +

Sentence Transformers

   +

FAISS

   +

OpenAI

```

to provide:

- Document management

- AI document processing

- Embedding generation

- Vector search

- Semantic search

- Related document discovery

- AI-generated explanations

- AI summaries

- AI categorization

- Retry handling

- Timeout handling

- Error handling

- Structured logging

- Health monitoring

The architecture is intentionally modular so that individual components can be replaced or scaled independently as the application evolves toward a production environment.