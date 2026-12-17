from chunker import get_chunks_from_doc
from dotenv import load_dotenv
from embedder import embed_chunks
from google import genai
import os

pdf_file_paths= [r'C:\Users\Admin\Desktop\not.pdf', r'C:\Users\Admin\Desktop\Profile\Mohit_Gupta_Resume.pdf']
load_dotenv()  # Load environment variables from .env file
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY is not set in .env")

llm_client = genai.Client(api_key=api_key)

chunks = get_chunks_from_doc(pdf_file_paths)
embed_chunks(chunks, client=llm_client)
print(len(chunks))
print(chunks[:2])