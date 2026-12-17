
from google.genai import types
from config import CONFIG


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

    batch_size = CONFIG["embedding"]["batch_size"]
    model = CONFIG["embedding"]["model"]
    dimensions = CONFIG["embedding"]["output_dimension"]

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]
        text_batch = [chunk['text'] for chunk in batch]
        response = client.models.embed_content(
            model=model,
            contents=text_batch,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT", output_dimensionality=dimensions)
        )
        if len(response.embeddings) != len(batch):
            raise ValueError("Mismatch between number of embeddings and number of chunks in the batch.")
        for chunk, embedding in zip(batch, response.embeddings):
            chunk['embedding'] = embedding.values
            chunk['embedding_dim'] = len(embedding.values)
            chunk['embedding_model'] = model

   