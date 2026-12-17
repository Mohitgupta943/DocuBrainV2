# Questions (park here, revisit after the step works)

## Chunking
- [ ] Should chunks cross page boundaries? (now: chunked within each page only)
- [ ] `split()` drops line breaks and structure. Does that hurt policy/legal docs?
- [ ] Recursive / sentence-aware / section-aware chunking: compare against baseline in P5
- [ ] Exact token counting with a real tokenizer vs words x 1.3
- [ ] Same file name in two folders gives the same chunk_id. Fix with document_id (step 4)

## Embeddings
- [ ] What are the 768 dimensions actually? How does the model learn them? (Level 3, month 5)
- [ ] Why cosine similarity and not dot product / Euclidean distance?
- [ ] What happens to stored vectors when the embedding model changes? (re-embed; store model name)

## Retrieval
- [ ] How does reranking work, and which reranker for P2 step 5?
- [ ] How to merge vector + keyword results (reciprocal rank fusion?)

## Code quality
- [ ] Add test_chunker.py (0, 20, 38, 400, 1000 words, blank pages)
- [ ] ruff format + type hints
- [ ] Separate PDF reading from chunking: get_chunks takes [(page_no, text)]