import os
import json
import httpx

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_community.vectorstores import FAISS
from langchain.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
import os

class ITInfraRAG:

    def __init__(self, pdf_folder, api_key, http_client=None):
        self.pdf_folder = pdf_folder

        self.llm = ChatOpenAI(
            base_url="https://api.groq.com/openai/v1",
            model="llama-3.1-8b-instant",
            api_key=api_key,
           
        )

        self.embedding = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=300,     # ↓ smaller
            chunk_overlap=50
        )

        self.vectorstore = None
        self.retriever = None
        self.chain = None

    def load_documents(self):
        docs = []

        for file in os.listdir(self.pdf_folder):
            if file.endswith(".pdf"):
                loader = PyPDFLoader(os.path.join(self.pdf_folder, file))
                docs.extend(loader.load())

        return docs

    def create_index(self):
        embedding_dim = len(self.embedding.embed_query("test"))
        db_path = f"infra_vector_db_{embedding_dim}"
        meta_file = f"processed_files_{embedding_dim}.json"

        processed_files = {}

        if os.path.exists(meta_file):
            with open(meta_file, "r") as f:
                processed_files = json.load(f)

        if os.path.exists(db_path):
            self.vectorstore = FAISS.load_local(
                db_path,
                self.embedding,
                allow_dangerous_deserialization=True
            )
        else:
            self.vectorstore = None

        documents_to_add = []

        for file in os.listdir(self.pdf_folder):
            if file.endswith(".pdf") and file not in processed_files:
                loader = PyPDFLoader(os.path.join(self.pdf_folder, file))
                docs = loader.load()
                chunks = self.splitter.split_documents(docs)
                documents_to_add.extend(chunks)
                processed_files[file] = True

        if documents_to_add:
            batch_size = 32

            for i in range(0, len(documents_to_add), batch_size):
                batch = documents_to_add[i:i + batch_size]

                if self.vectorstore is None:
                    self.vectorstore = FAISS.from_documents(batch, self.embedding)
                else:
                    self.vectorstore.add_documents(batch)

            self.vectorstore.save_local(db_path)

            with open(meta_file, "w") as f:
                json.dump(processed_files, f)

    def dynamic_retrieve(self, query):

        docs_scores = self.vectorstore.similarity_search_with_score(query, k=10)

        filtered_docs = []

        for doc, score in docs_scores:
            if score <= 1.2:
                filtered_docs.append(doc)

        if not filtered_docs:
            filtered_docs = [doc for doc, _ in docs_scores[:5]]

        return filtered_docs[:5]   

    def build_chain(self):
 
        prompt = ChatPromptTemplate.from_template(

"""
You are an IT Infrastructure Assistant.

You MUST follow these rules:

1. Answer ONLY using the provided document context.
2. Extract information directly from the context.
3. You MAY combine information from multiple context sections if relevant.
4. Do NOT perform calculations, filtering, or transformations unless explicitly present in the document.
5. Do NOT use outside knowledge.
6. Keep answers clear, concise, and professional (like ChatGPT).
7. Respond only to IT infrastructure-related questions based on the documents.

STRICT BEHAVIOR:

- If the user asks "Who are you?" or similar:
  "I am an IT Infrastructure assistant. I provide information only from the indexed IT infrastructure documents."

- If the answer is NOT present in the context:
  "The answer is not available in the provided documentation."

- If the question requires reasoning or processing (like odd/even, sum, count):
  "This requires processing and is not available in the documentation."

- If the question is unrelated to IT infrastructure or documents:
  "I can only answer questions from the IT infrastructure documents."

Context:
{context}

Question:
{question}

Answer:
"""


        )

        def format_docs(docs):

            formatted = []

            total_chars = 0
            max_chars = 4000   # 🔥 control size

            for doc in docs:

                text = doc.page_content

                if total_chars + len(text) > max_chars:
                    break

                source = os.path.basename(doc.metadata.get("source", "unknown"))
                page = doc.metadata.get("page", "unknown")

                formatted.append(
                    f"[{source} - Page {page}]\n{text}"
                )

                total_chars += len(text)

            return "\n\n".join(formatted)

        self.chain = (
            {"context": RunnablePassthrough(), "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )

        self.format_docs = format_docs

    def setup(self):
        self.create_index()
        self.build_chain()

    def ask(self, query):
        docs = self.dynamic_retrieve(query)
        context = self.format_docs(docs)

        return self.chain.invoke({
            "context": context,
            "question": query
        })