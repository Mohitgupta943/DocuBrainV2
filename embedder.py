
from google import genai
from google.genai import types
from config import CONFIG


batch_size = CONFIG["embedding"]["batch_size"]
model = CONFIG["embedding"]["model"]
dimensions = CONFIG["embedding"]["output_dimension"]

def get_embeddings(texts:list, embedding_type:str, client:genai.Client):
    return client.models.embed_content(
            model=model,
            contents=texts,
            config=types.EmbedContentConfig(task_type=embedding_type, output_dimensionality=dimensions)
    )

def embed_query(query,client):
    """
    Add Gemini embedding to a query string.

    Args:
        query (str): The query string to embed.
        client (genai.Client): Gemini API client.

    Returns:
        dict: A dictionary containing the query, its embedding, embedding dimension, and embedding model.
    """
    response = get_embeddings([query], embedding_type="RETRIEVAL_QUERY", client=client)
    if len(response.embeddings) != 1:
        raise ValueError("Expected one embedding for the query.")
    
    embedding = response.embeddings[0]
    return {
        'query': query,
        'embedding': embedding.values,
        'embedding_dim': len(embedding.values),
        'embedding_model': model
    }


def embed_chunks(chunks, client):
    """
    Add Gemini embeddings to each chunk, calling the API in batches.

    Args:
        chunks (list[dict]): Chunk records from the chunker; each needs a 'text' key.
        client (genai.Client): Gemini API client.

    Returns:
        list[dict]: The same chunks, each with 'embedding' (list of floats),
        'embedding_dim' and 'embedding_model' added.

    Raises:
        ValueError: If the API returns a different number of embeddings than texts sent.
    """

    
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]
        text_batch = [chunk['text'] for chunk in batch]
        response = get_embeddings(text_batch, embedding_type="RETRIEVAL_DOCUMENT", client=client)
        if len(response.embeddings) != len(batch):
            raise ValueError("Mismatch between number of embeddings and number of chunks in the batch.")
        for chunk, embedding in zip(batch, response.embeddings):
            chunk['embedding'] = embedding.values
            chunk['embedding_dim'] = len(embedding.values)
            chunk['embedding_model'] = model
    return chunks

   