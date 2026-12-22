-- DocuMind schema v1. Safe to re-run.
create extension if not exists vector;

create table if not exists chunks (
  chunk_id        text primary key,
  file_name       text not null,
  page_no         int  not null,
  chunk_index     int  not null,
  text            text not null,
  token_estimate  int,
  embedding       vector(768) not null,
  embedding_model text not null,
  text_search     tsvector generated always as (to_tsvector('english', text)) stored,
  created_at      timestamptz default now()
);

create index if not exists chunks_embedding_idx   on chunks using hnsw (embedding vector_cosine_ops);
create index if not exists chunks_text_search_idx on chunks using gin  (text_search);
create index if not exists chunks_file_name_idx   on chunks (file_name);