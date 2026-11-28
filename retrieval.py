from config import CHROMA_DIR, EMBEDDING_MODEL, model_kwargs
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from functools import lru_cache

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

@lru_cache(maxsize=1)
def load_vector_db():
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL, model_kwargs=model_kwargs)
    return Chroma(persist_directory=str(CHROMA_DIR), embedding_function=embeddings)