# 🤖 RAG ChatBot — IT Infrastructure Assistant

> A Retrieval-Augmented Generation (RAG) chatbot that answers questions **strictly from your own IT infrastructure documents** — powered by Groq LLM, HuggingFace embeddings, FAISS vector search, and a Streamlit frontend.

---

Think of it like giving ChatGPT your company's internal manuals — and it will only answer from those, nothing else.

---

## 🎯 What This Project Does

You upload IT infrastructure PDFs (server guides, network docs, runbooks, etc.) and the chatbot:

- First store all chunks of you pdf files data into vectordb
- Retrive relevent chunks data based user question through embedding model
- Gives accurate answers **only from your documents** by using grok llm
- Tells you honestly when the answer is not in the docs

No hallucinations. No outside knowledge. Just your documents.

---

## 🖥️ Demo Preview

```
You:  What is the backup schedule for the production server?
Bot:  According to [server_policy.pdf - Page 4], production servers 
      are backed up daily at 2:00 AM UTC using incremental snapshots...

You:  What is the capital of France?
Bot:  I can only answer questions from the IT infrastructure documents.
```

---

## ⚙️ How It Works — Architecture

```
Your PDFs
   ↓
PDF Loader (LangChain PyPDFLoader)
   ↓
Text Chunker (RecursiveCharacterTextSplitter — 300 chars, 50 overlap)
   ↓
HuggingFace Embeddings (all-MiniLM-L6-v2)
   ↓
FAISS Vector Store (saved locally, incremental — only new files processed)
   ↓
User Question → Similarity Search (top 10 → filtered by score ≤ 1.2)
   ↓
Context + Question → Groq LLM (LLaMA 3.1 8B Instant)
   ↓
Answer shown in Streamlit UI
```

---

## 🚀 Key Features

| Feature | Detail |
|---------|--------|
| 📄 Multi-PDF Support | Drop any number of PDFs into the folder — all get indexed |
| ⚡ Incremental Indexing | Only newly added files are processed — existing index is reused |
| 🔍 Smart Retrieval | Similarity score filtering (≤ 1.2) ensures only relevant chunks are used |
| 🧠 Groq LLM | LLaMA 3.1 8B Instant via Groq API — fast and free to use |
| 🗂️ Local Vector Store | FAISS index saved to disk — no need to re-embed on every run |
| 🚫 Strict Answer Scope | Bot refuses to answer anything outside the documents |
| 🖥️ Streamlit Frontend | Clean chat interface — no coding needed to use it |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python | Core language |
| LangChain | RAG pipeline orchestration |
| Groq API | LLM inference (LLaMA 3.1 8B Instant) |
| HuggingFace `all-MiniLM-L6-v2` | Text embedding model (runs locally, free) |
| FAISS | Fast local vector similarity search |
| PyPDFLoader | PDF text extraction |
| Streamlit | Chat frontend UI |

---

## 📁 Project Structure

```
├── vendor/                          # Put your IT infrastructure PDFs here
│   └── your_docs.pdf
├── pipeline.py                    # Core RAG pipeline (loader, index, retriever, chain)
├── app.py                         # Streamlit frontend
├── processed_files_384.json       # Tracks which PDFs have been indexed
├── requirements.txt
└── README.md
```

---

## 🔧 Setup & Run

### 1. Clone the repository
```bash
git clone https://github.com/your-username/RAG-ChatBot.git
cd RAG-ChatBot
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add your documents
Drop your IT infrastructure PDF files into the `vendor/` folder.

### 4. Set your Groq API key
Get a free API key from [console.groq.com](https://console.groq.com) and set it:
```bash
export GROQ_API_KEY="your_api_key_here"
```

### 5. Run the app
```bash
streamlit run app.py
```

The app will open in your browser. Ask away!

---

## 🧠 Pipeline Deep Dive (`pipeline.py`)

### Document Loading
```python
PyPDFLoader  →  loads all PDFs from the folder
RecursiveCharacterTextSplitter  →  chunk_size=300, overlap=50
```
Small chunks keep retrieval precise — avoids pulling in irrelevant surrounding text.

### Embedding & Indexing
```python
HuggingFaceEmbeddings("all-MiniLM-L6-v2")  →  384-dim vectors
FAISS.from_documents()  →  saved locally as infra_vector_db_384/
```
A `processed_files.json` tracker ensures already-indexed PDFs are skipped on the next run.

### Smart Retrieval
```python
similarity_search_with_score(query, k=10)
→ keep docs with score ≤ 1.2
→ fallback to top 5 if nothing passes the threshold
→ cap at 5 docs, max 4000 chars of context
```

### Strict Prompt Design
The LLM is given strict instructions:
- Answer only from provided context
- Say "not available" if the answer isn't in the docs
- Refuse off-topic or computational questions
- Never use outside knowledge

---

## About This Project

This project was built to explore how RAG can make LLMs useful in enterprise IT environments — where accuracy and staying within the bounds of internal documentation is critical. The strict prompt design and score-filtered retrieval make this a reliable, hallucination-resistant assistant.
