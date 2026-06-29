from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

def ask_question(question: str):
    print("1. Loading database and embedding model...")
    # Must use the exact same embedding model we used for ingestion
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2", 
        model_kwargs={'device': 'cpu'}
    )
    vector_store = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
    
    # Set up the retriever to grab the top 2 most relevant chunks
    retriever = vector_store.as_retriever(search_kwargs={"k": 2})

    print("2. Connecting to local LLM (Ollama)...")
    llm = Ollama(model="llama3")

    print("3. Generating answer...")
    # The System Prompt is crucial for preventing hallucinations
    system_prompt = (
        "You are an Enterprise Knowledge Assistant. "
        "Use the following pieces of retrieved context to answer the question. "
        "If you don't know the answer, say that you don't know. "
        "Keep your answer concise. "
        "\n\nContext: {context}"
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    # Build the chain that ties the retriever, prompt, and LLM together
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)

    # Execute the query
    response = rag_chain.invoke({"input": question})

    print("\n" + "="*40)
    print(f"QUESTION: {question}")
    print("="*40)
    print(f"\nANSWER:\n{response['answer']}")
    
    print("\nSOURCES:")
    # Extract metadata to fulfill the source citation requirement
    for doc in response["context"]:
        source_file = doc.metadata.get('source', 'Unknown').split('/')[-1].split('\\')[-1]
        page = doc.metadata.get('page', 'Unknown')
        print(f"- {source_file} (Page {page})")
    print("="*40 + "\n")

if __name__ == "__main__":
    # Test our two dummy documents!
    ask_question("What is the employee leave policy?")
    ask_question("How many days do I have to get a refund?")