from pathlib import Path
BASE_DIR = Path(__file__).parent
PAPERS_DIR = BASE_DIR / "data" / "papers"
DB_PATH  = BASE_DIR / "data" / "library.db"
CHROMA_DIR = BASE_DIR / "data" / "chroma"
Path(PAPERS_DIR).mkdir(parents=True, exist_ok=True)

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP =  200
RETRIEVAL_K =  4

model_kwargs={"device": "cuda"}
LLM_BACKEND = "ollama"
OLLAMA_MODEL = "deepseek-r1"
LLM_TEMPERATURE = 0.6 # A little higher for better "reasoning"