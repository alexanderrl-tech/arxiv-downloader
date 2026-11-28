from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import arxiv
from config import PAPERS_DIR, CHUNK_SIZE, CHUNK_OVERLAP

def load_pdf(path):
    return PyPDFLoader(str(path)).load()

def chunk_documents(pages):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    return splitter.split_documents(pages)

def search_arxiv(query):
    search = arxiv.Search(query=query, max_results=1)
    results = list(search.results())
    Path(PAPERS_DIR).mkdir(parents=True, exist_ok=True)
    if results:
        paper = results[0]
        paper.download_pdf(dirpath=PAPERS_DIR, filename=f"{paper.get_short_id()}.pdf")
        return paper.title
    else:
        return None
    
def db_sync(vector_db):
    existing = {m["source"] for m in vector_db.get(include=["metadatas"])["metadatas"]}

    new_chunks = []
    for pdf in Path(PAPERS_DIR).glob("*.pdf"):
        if str(pdf) in existing:
            continue
        new_chunks.extend(chunk_documents(load_pdf(pdf)))

    if new_chunks:
        vector_db.add_documents(new_chunks)
    return len(new_chunks)