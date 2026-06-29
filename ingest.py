from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

def build_vector_database(data_directory: str, persist_directory: str):
    print("1. Loading documents...")
    loader = PyPDFDirectoryLoader(data_directory)
    documents = loader.load()
    print(f"Loaded {len(documents)} pages.")

    print("2. Chunking text...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        length_function=len,
        add_start_index=True 
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks.")

    print("3. Generating local embeddings and indexing...")
    # This downloads a lightweight, highly efficient model to your machine automatically on the first run
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'}  # Keeps it lightweight; use 'cuda' if you have an Nvidia GPU setup later
    )
    
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory
    )
    
    print(f"Vector database built successfully at {persist_directory}")
    return vector_store

if __name__ == "__main__":
    build_vector_database(data_directory="./data", persist_directory="./chroma_db")