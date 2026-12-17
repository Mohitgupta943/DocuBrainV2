# Questions (park here, revisit after the step works)

## Chunking
- [ ] Should chunks cross page boundaries? (now: chunked within each page only)
- [ ] `split()` drops line breaks and structure. Does that hurt policy/legal docs?
- [ ] Recursive / sentence-aware / section-aware chunking: compare against baseline in P5
- [ ] Exact token count: compare `client.models.count_tokens()` vs words x 1.3 on real chunks
- [ ] Same file name in two folders gives the same chunk_id. Fix with document_id (step 4)

## Text quality
- [ ] PDF extraction noise: icon fonts appear as "/_475", "/envelope_alt" in resume text.
      Clean text before chunking? (regex / filter non-words)

## Embeddings
- [ ] What are the 768 dimensions actually? How does the model learn them? 
- [x] What do embeddings look like? → list of 768 floats, values roughly -0.2 to 0.2 (seen 17 Dec)
- [x] What happens when the embedding model changes? → all stored vectors must be re-embedded;
      store embedding_model per chunk (done)
- [ ] Try gemini-embedding-2 (uses task prefixes, not task_type). Compare vs -001 in P5 eval
- [ ] Max texts per embed call: docs unclear (older API: 100). Test 100 vs 101 when it matters

## Rate limits / cost
- [ ] Free tier = 100 RPM, 30K TPM, 1K RPD. A 100-page PDF (~150 chunks) takes ~3 min to index.
      Misses the "<60s indexing" spec on free tier → note for clients: paid tier needed
- [ ] Simple 429 handling now (sleep 60s); proper retry with backoff in step 3

## Retrieval
- [x] How to compare embeddings? → cosine similarity (industry default; ignores vector length).
      Dot product = same when vectors are normalized. Euclidean more for images/clustering.
      Implemented with vectorized numpy.
- [ ] "Not found" threshold: unrelated ≈ 0.60–0.62, relevant ≈ 0.77–0.84 (17 Dec, 7 chunks).
      Fixed threshold is fragile → combine score cut-off + LLM told to say "not found"
- [ ] Re-check score floor/threshold once there are 20+ real documents
- [ ] When does brute-force search get too slow? (ANN indexes: HNSW in pgvector, FAISS)
- [ ] How does reranking work, and which reranker for P2 step 5?
- [ ] How to merge vector + keyword results (reciprocal rank fusion?)

## Code quality
- [ ] Add test_chunker.py (0, 20, 38, 400, 1000 words, blank pages)
- [ ] ruff format + type hints
- [ ] Separate PDF reading from chunking: get_chunks takes [(page_no, text)]