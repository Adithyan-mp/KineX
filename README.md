# KineX

**Evidence-Informed AI for Human Movement Science**

KineX is a Retrieval-Augmented Generation (RAG) system designed for biomechanics, sports science, and human performance research. It retrieves relevant scientific literature and generates evidence-informed answers grounded in research documents.

---

## Overview

Traditional language models often generate answers without access to domain-specific scientific evidence. KineX addresses this problem by combining semantic retrieval, reranking, and large language models to provide responses based on sports science and biomechanics literature.

The system retrieves relevant research papers, coaching manuals, and technical documents before generating a response, reducing hallucinations and improving factual grounding.

---

## Features

* Semantic search over sports science literature
* Dense vector retrieval using transformer embeddings
* Hybrid search with vector and keyword retrieval
* Cross-encoder reranking
* Research-grounded answer generation
* Conversation memory support
* FastAPI backend
* React frontend chatbot
* Weaviate vector database integration

---

## System Architecture

```text
User Query
    │
    ▼
Query Processing
    │
    ▼
Embedding Model
(all-MiniLM-L6-v2)
    │
    ▼
Weaviate Hybrid Search
    │
    ▼
Top-K Retrieved Chunks
    │
    ▼
Cross Encoder Reranker
(ms-marco-MiniLM-L-6-v2)
    │
    ▼
Relevant Context
    │
    ▼
LLM Generation
(Llama 3.3 70B via Groq)
    │
    ▼
Final Response
```

---

## Dataset

The knowledge base consists of curated scientific literature in:

* Biomechanics
* Exercise Physiology
* Strength and Conditioning
* Human Performance
* Motor Control
* Injury Prevention
* Recovery Science

Sources include:

* Peer-reviewed research papers
* Technical reports
* Coaching manuals
* Educational resources

---

## Retrieval Pipeline

### 1. Document Processing

Documents are:

* Extracted from PDFs
* Cleaned and normalized
* Converted to structured text
* Split into retrievable chunks

### 2. Chunking

```python
chunk_size = 512
chunk_overlap = 100
```

Recursive text splitting is used to preserve semantic context while maintaining retrieval efficiency.

### 3. Embedding

Model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Each chunk is converted into a dense vector representation and stored in Weaviate.

### 4. Retrieval

KineX performs:

* Dense vector search
* Hybrid retrieval
* Relative score fusion

### 5. Reranking

Model:

```text
cross-encoder/ms-marco-MiniLM-L-6-v2
```

Retrieved chunks are reranked according to query relevance.

### 6. Generation

Model:

```text
Llama 3.3 70B Versatile
```

The language model generates answers using only the retrieved evidence.

---

## Technology Stack

### Backend

* Python
* FastAPI
* Sentence Transformers
* Weaviate
* Cross Encoder Reranking
* Groq API

### Frontend

* React
* TypeScript
* Material UI
* Vite

### Deployment

* Railway (Backend)
* Vercel (Frontend)
* Weaviate Cloud

---

## Project Structure

```text
KineX
│
├── backend
│   ├── rag
│   │   ├── retrieval.py
│   │   ├── generation.py
│   │   ├── prompting.py
│   │   ├── query_processing.py
│   │   └── models.py
│   │
│   ├── db
│   │   ├── db.py
│   │   └── utils.py
│   │
│   ├── ingest
│   │   ├── extraction.py
│   │   ├── chunking.py
│   │   └── embedding.py
│   │
│   └── main.py
│
├── frontend
│   ├── src
│   ├── public
│   └── package.json
│
├── data
├── docs
└── README.md
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/KineX.git
cd KineX
```

### Backend Setup

```bash
cd backend

python -m venv venv

source venv/bin/activate
# Windows:
# venv\Scripts\activate

pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file:

```env
WEAVIATE_URL=
WEAVIATE_API_KEY=
GROQ_API_KEY=
```

### Start Backend

```bash
uvicorn main:app --reload
```

Backend:

```text
http://localhost:8000
```

### Frontend Setup

```bash
cd frontend

npm install
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

## Example Questions

### Physiology

* What causes muscle hypertrophy?
* How does VO₂ max affect endurance performance?
* What physiological adaptations occur during aerobic training?

### Biomechanics

* What is ground reaction force?
* How does tendon stiffness affect jumping performance?
* What role does angular momentum play in sports movement?

### Performance

* What training methods improve explosive strength?
* How does sleep affect athletic recovery?
* What mechanisms contribute to fatigue during high-intensity exercise?

---

## Current Limitations

* Performance depends on document coverage.
* Scientific consensus may evolve over time.
* Responses are limited to available literature.
* Not intended for medical diagnosis or treatment.

---

## Future Improvements

* Domain-specific embedding model training
* Multi-query retrieval
* HyDE retrieval
* Query rewriting
* Citation generation
* Source highlighting
* Evaluation dashboard
* Research paper recommendation system
* Knowledge graph integration

---

## Mission

KineX aims to bridge the gap between scientific research and practical application by making sports science knowledge accessible through natural language interaction.

**Evidence-Informed AI for Human Movement Science.**
