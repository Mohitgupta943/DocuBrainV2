import os

import numpy as np
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

load_dotenv()

with psycopg.connect(os.getenv("DB_URL")) as conn:
    register_vector(conn)  # lets psycopg send/receive vector(768) columns

    # 1. Insert one test chunk (fake embedding: 768 random numbers)
    conn.execute(
        """
        insert into chunks (chunk_id, file_name, page_no, chunk_index, text,
                            token_estimate, embedding, embedding_model)
        values (%s, %s, %s, %s, %s, %s, %s, %s)
        on conflict (chunk_id) do nothing
        """,
        ("test_Page_1_Chunk_1", "test.pdf", 1, 1, "Hello from DocuMind",
         5, np.random.rand(768), "test-model"),
    )

    # 2. Read it back
    row = conn.execute(
        "select chunk_id, file_name, page_no, text, embedding from chunks where chunk_id = %s",
        ("test_Page_1_Chunk_1",),
    ).fetchone()

    chunk_id, file_name, page_no, text, embedding = row
    print("Read back:", chunk_id, file_name, page_no, text)
    print("Embedding length:", len(embedding.to_list()))