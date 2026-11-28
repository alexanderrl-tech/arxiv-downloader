import sqlite3
from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS papers (
    arxiv_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    authors TEXT,
    abstract TEXT,
    published TEXT,
    pdf_path TEXT,
    file_hash TEXT,
    status TEXT NOT NULL DEFAULT 'pending'
                 CHECK (status IN ('pending', 'indexed', 'failed')),
    error TEXT,
    chunk_count INTEGER DEFAULT 0,
    topic TEXT,
    ingested_at TEXT
);

CREATE TABLE IF NOT EXISTS ingestion_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    arxiv_id TEXT NOT NULL,
    stage TEXT NOT NULL,
    ok BOOLEAN NOT NULL,
    duration_s REAL,
    message TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with _connect() as conn:
        conn.executescript(SCHEMA)

def add_paper(paper):    
    sql = """
    INSERT OR IGNORE INTO papers
        (arxiv_id, title, authors, abstract, published, pdf_path, topic)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    values = (
        paper["arxiv_id"], paper["title"],
        paper.get("authors"), paper.get("abstract"), paper.get("published"),
        paper.get("pdf_path"), paper.get("topic"),
    )
    with _connect() as conn:
        conn.execute(sql, values)

def get_paper(arxiv_id):
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM papers WHERE arxiv_id = ?", (arxiv_id,)
        ).fetchone()
    return dict(row) if row else None

def list_papers():
    with _connect() as conn:
        rows = conn.execute(
            "SELECT arxiv_id, title, status, chunk_count, error "
            "FROM papers ORDER BY rowid DESC"
        ).fetchall()
    return [dict(r) for r in rows]

def set_status(arxiv_id, status, error=None, chunk_count=None):
    sql = """
    UPDATE papers
    SET status = ?,
        error = ?,
        chunk_count = COALESCE(?, chunk_count),
        ingested_at = CASE WHEN ? = 'indexed' THEN CURRENT_TIMESTAMP ELSE ingested_at END
    WHERE arxiv_id = ?
    """
    values = (status, error, chunk_count, status, arxiv_id)
    with _connect() as conn:
        conn.execute(sql, values)


def log_stage(arxiv_id, stage, ok, duration_s, message=""):
    sql = """
    INSERT INTO ingestion_log
        (arxiv_id,stage,ok,
        duration_s,message)
    VALUES (?,?,?,?,?)
    """
    values = (arxiv_id, stage, ok, duration_s, message)
    with _connect() as conn:
        conn.execute(sql, values)

if __name__ == "__main__":
    init_db()
    p = {"arxiv_id": "test.0001", "title": "Don't Panic: A Test"}
    add_paper(p); add_paper(p)          # second call should do nothing
    print(get_paper("test.0001"))       # status 'pending'
    set_status("test.0001", "failed", error="boom")
    set_status("test.0001", "indexed", chunk_count=42)
    print(get_paper("test.0001"))       # indexed, 42 chunks, error None, ingested_at set
    log_stage("test.0001", "embed", True, 1.23, "ok")
    print(list_papers())