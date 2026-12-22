import numpy as np
from db import search_query_in_db


def search_query(query_embedding, k):
    return search_query_in_db(query_embedding, k)
    
   
def top_k(query_vec, chunks, k):
    matrix = np.array([c["embedding"] for c in chunks])   # shape: (num_chunks, 768)
    query = np.array(query_vec)                           # shape: (768,)

    scores = matrix @ query / (np.linalg.norm(matrix, axis=1) * np.linalg.norm(query))
    best = np.argsort(scores)[::-1][:k]                   # indexes of the top k, highest first

    return [(float(scores[i]), chunks[i]) for i in best]