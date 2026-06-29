# System Design Document: Enterprise Knowledge Assistant

## 1. High-Level Architecture
The Enterprise Knowledge Assistant is designed as a sovereign, privacy-first Retrieval-Augmented Generation (RAG) system. It operates entirely locally, ensuring that sensitive enterprise data (e.g., HR policies, financial guidelines) never leaves the corporate perimeter. 

The architecture consists of three primary layers:
*   **Data Ingestion Layer:** Processes raw PDF documents, extracts text, and chunks the data while preserving metadata.
*   **Retrieval & Storage Layer:** Converts text chunks into dense vector representations and stores them for low-latency semantic search.
*   **Generation & UI Layer:** Orchestrates the user query, retrieves relevant context, prompts the Local LLM, and displays cited answers via a web interface.

## 2. Data Flow
1.  **Ingestion:** Enterprise PDFs are placed in the `/data` directory. `PyPDFDirectoryLoader` reads the files, extracting both the text and metadata (filename and page number).
2.  **Chunking:** A `RecursiveCharacterTextSplitter` segments the text into 1000-character chunks with a 150-character overlap, preserving contextual boundaries (paragraphs and sentences).
3.  **Embedding & Indexing:** Chunks are passed through a local HuggingFace embedding model (`all-MiniLM-L6-v2`) to generate vector embeddings, which are persistently indexed in ChromaDB.
4.  **Query Execution:** A user submits a natural language query via the Streamlit UI. The query is embedded using the same MiniLM model.
5.  **Retrieval:** ChromaDB performs a similarity search, returning the top-k most relevant chunks.
6.  **Generation:** The retrieved chunks and the user's query are injected into a strict system prompt. The prompt is processed by `Llama3` (via Ollama), which synthesizes an answer strictly bound by the provided context.

## 3. Component Explanation & Technology Choices
*   **LangChain:** Acts as the orchestration framework tying the retriever and LLM together.
*   **ChromaDB:** Chosen for local, persistent vector storage. It requires no cloud infrastructure, eliminating data egress risks.
*   **HuggingFace (`all-MiniLM-L6-v2`):** A highly efficient, lightweight (90MB) embedding model that runs effectively on CPU, ideal for rapid prototyping and privacy-first deployments.
*   **Ollama (`Llama3`):** Selected as the LLM engine to ensure complete data sovereignty and prevent enterprise knowledge from being sent to external APIs (like OpenAI).
*   **Streamlit:** Provides a rapid, interactive chat interface that maintains session state (conversation memory) and elegantly surfaces source citations.

## 4. Scalability Considerations
While the current architecture is optimized for a secure, single-tenant local deployment, it can be scaled for enterprise-wide production:
*   **Vector Storage:** As document volume grows, the local ChromaDB instance can be migrated to a distributed vector database like Weaviate or Pinecone.
*   **LLM Hosting:** The Ollama instance can be moved to dedicated GPU-backed servers (e.g., AWS EC2 with NVIDIA GPUs) behind a load balancer to handle concurrent user requests.
*   **Ingestion Pipeline:** The synchronous script can be upgraded to an asynchronous, event-driven pipeline (e.g., Apache Kafka or AWS SQS) that automatically indexes new documents as they are uploaded to a cloud storage bucket.
*   **Hybrid Search:** To improve retrieval accuracy across diverse document types, the semantic search can be combined with a lexical BM25 keyword search, followed by a Cross-Encoder re-ranking step.