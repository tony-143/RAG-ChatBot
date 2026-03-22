# RAG ChatBot — IT Infrastructure Assistant

## About This Project

This project was built to explore how RAG can make LLMs useful in enterprise IT environments — where accuracy and staying within the bounds of internal documentation is critical. The strict prompt design and score-filtered retrieval make this a reliable, hallucination-resistant assistant.

---

Think of it like giving AIChatBot your company's internal manuals — and it will only answer from those, nothing else with secure of all your organisation data.

---

## 🎯 What This Project Does

You upload IT infrastructure PDFs (server guides, network docs, runbooks, etc.) and the chatbot:

- First store all chunks of you pdf files data into vectordb
- Retrive relevent chunks data based user question through embedding model
- Gives accurate answers **only from your documents** by using grok llm
- Tells you honestly when the answer is not in the docs

No hallucinations. No outside knowledge. Just your documents.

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
