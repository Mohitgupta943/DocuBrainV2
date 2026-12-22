import os

from dotenv import load_dotenv
from google import genai

from chunker import get_chunks_from_doc
from embedder import embed_chunks, embed_query
from llm_client import generate_final_answer_with_llm
from retriever import search_query, top_k
from utils import filter_processed_files
from db import save_chunks_in_db, get_pool



def main():
    pdf_file_paths = [
    r"C:\Users\Admin\Desktop\not.pdf",
    r"C:\Users\Admin\Desktop\Profile\Mohit_Gupta_Resume.pdf",
    ]
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in .env")

    client = genai.Client(api_key=api_key)

    filtered_paths = filter_processed_files(pdf_file_paths)
    print(f"Filtered paths: {filtered_paths}")

    chunks = get_chunks_from_doc(filtered_paths)
    processed_chunks = embed_chunks(chunks, client=client)
    save_chunks_in_db(processed_chunks)

    while True:
        query = input("Enter your query (or type 'exit' to quit): ")
        if query.strip().lower() in ("exit", "quit"):
            break

        embedded_query = embed_query(query, client=client)
        top_k_results = search_query(embedded_query['embedding'], k=5)  # Assuming you want the top 5 results
        label_to_chunk = {f"S{i}": chunk for i, (score, chunk) in enumerate(top_k_results, start=1)}

        result = generate_final_answer_with_llm(query, top_k_results, client=client)
        if result is None:
            print("Could not answer (see error above).")
        elif result.status == "not_found":
            print("I couldn't find this in your documents.")
        else:
            sources = [
                f"[{c}] {label_to_chunk[c]['file_name']}, p.{label_to_chunk[c]['page_no']}]"
                for c in dict.fromkeys(result.citations)
                if c in label_to_chunk
            ]
            print(result.answer)
            print("\nSources:")
            for source in sources:
                print(source)
            print()


if __name__ == "__main__":
    load_dotenv()
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye!")
    finally:
        get_pool().close()