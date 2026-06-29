import streamlit as st
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

# 1. Configure the Page
st.set_page_config(page_title="Enterprise Knowledge Assistant", page_icon="📚", layout="centered")
st.title("📚 Enterprise Knowledge Assistant")
st.markdown("Ask questions based on internal company documents.")

# 2. Initialize Conversation Memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 3. Load the RAG Pipeline (Cached for speed)
@st.cache_resource
def load_rag_chain():
    # Load identical embedding model and database
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2", 
        model_kwargs={'device': 'cpu'}
    )
    vector_store = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
    
    # Retrieve top 2 chunks
    retriever = vector_store.as_retriever(search_kwargs={"k": 2})
    
    # Connect to local Ollama
    llm = Ollama(model="llama3")
    
    # Strict system prompt to prevent hallucination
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

    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    return rag_chain

rag_chain = load_rag_chain()

# 4. Handle User Input & Generation
if prompt := st.chat_input("Ask a question about company policies..."):
    
    # Display user's question
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate and display the assistant's response
    with st.chat_message("assistant"):
        with st.spinner("Searching internal documents..."):
            
            # Execute RAG pipeline
            response = rag_chain.invoke({"input": prompt})
            answer = response["answer"]
            
            # Extract and format sources
            sources = []
            for doc in response["context"]:
                source_file = doc.metadata.get('source', 'Unknown').split('/')[-1].split('\\')[-1]
                page = doc.metadata.get('page', 'Unknown')
                sources.append(f"{source_file} (Page {page})")
            
            # Deduplicate sources (in case k=2 pulls two chunks from the exact same page)
            unique_sources = list(set(sources))
            source_text = "\n\n**Sources:**\n" + "\n".join([f"- {s}" for s in unique_sources])
            
            # Combine answer and citations
            full_response = answer + source_text
            st.markdown(full_response)
    
    # Save assistant response to memory
    st.session_state.messages.append({"role": "assistant", "content": full_response})