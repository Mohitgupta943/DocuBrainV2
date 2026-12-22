from collections import defaultdict
from functools import lru_cache
import os

from psycopg_pool import ConnectionPool
from config import CONFIG

from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
import numpy as np

@lru_cache(maxsize=1)
def get_pool():
    db_url = os.getenv("DB_URL")
    if not db_url:
        raise RuntimeError("DB_URL is not set in .env")
    return ConnectionPool(db_url, min_size=1, 
                          max_size=5, 
                          kwargs={"row_factory": dict_row},
                          configure=register_vector, open=True)

def save_chunks_in_db(chunks):
    rows = [
        (c["chunk_id"], c["file_name"], c["page_no"], c["chunk_index"], c["text"],
         c["token_estimate"], np.array(c["embedding"], dtype=np.float32), c["embedding_model"])
        for c in chunks
    ]
    with get_pool().connection() as conn:          # borrow, auto-commit, return to pool
        with conn.cursor() as cur:
            cur.executemany(
                """
                insert into chunks (chunk_id, file_name, page_no, chunk_index, text,
                                    token_estimate, embedding, embedding_model)
                values (%s, %s, %s, %s, %s, %s, %s, %s)
                on conflict (chunk_id) do nothing
                """,
                rows,
            )

def is_file_already_proceesed(file_names):
    file_status = defaultdict(lambda: False)  # Default to False for files not found in the database
    with get_pool().connection() as conn:
        for file_name in file_names:
            result = conn.execute("SELECT * FROM chunks WHERE file_name = %s LIMIT 1", (file_name,)).fetchone()
            if result:
                file_status[file_name] = True
    return file_status

def search_query_in_db(query_embedding, k):
    with get_pool().connection() as conn:
        rows = conn.execute(
            """
            SELECT chunk_id, file_name, page_no, chunk_index, text,
                   embedding <=> %s AS distance
            FROM chunks
            ORDER BY distance
            LIMIT %s
            """,
            (np.array(query_embedding, dtype=np.float32), k),
        ).fetchall()
    return [(1 - row["distance"], row) for row in rows]
            