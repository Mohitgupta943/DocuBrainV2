import re
import pypdf as pdf
from pathlib import Path
from config import CONFIG



def get_chunks_from_doc(doc_file_paths):
    """
    This function takes a list of document file paths, extracts text from each document, and splits the text into chunks.
    
    Args:
        doc_file_paths (list): A list of file paths to the documents.
    
    Returns:
        list: A list of text chunks extracted from the documents.
    """
    chunks = []
    for file_path in doc_file_paths:
        file_name = Path(file_path).name
        reader = pdf.PdfReader(file_path)
        chunk = get_chunks(reader,file_name, CONFIG["chunking"]["chunk_words"],  CONFIG["chunking"]["overlap_words"])
        chunks.extend(chunk)
    return chunks

def get_chunks(pdf_reader, file_name, chunk_words_window, overlap_words):
    """
    Extract word-based text chunks from each page of a PDF.

    Args:
        pdf_reader (PdfReader): PDF reader containing the pages to process.
        file_name (str): Source PDF filename, used in chunk IDs and citations.
        chunk_words_window (int): Maximum number of words in each chunk.
        overlap_words (int): Number of words shared by consecutive chunks.

    Returns:
        list[dict]: Chunk records with chunk_id, text, page_no, file_name,
        chunk_index, start_index, end_index and token_estimate.

    Raises:
        ValueError: If overlap_words is greater than or equal to chunk_words_window.
    """
    chunks_list=[]
    if overlap_words >= chunk_words_window:
        raise ValueError("overlap must be smaller than chunk_words_window")
    
    for page_no,page in enumerate(pdf_reader.pages, start=1):
        words = re.findall(r"\S+\s*", page.extract_text() or "")
        index=0 
        chunk_index=1
        while index<len(words):
            start_index = index
            chunk_words = words[start_index:start_index+chunk_words_window]
            # Skip a tail chunk that only repeats the previous chunk's overlap
            if start_index>0 and len(chunk_words) <= overlap_words:
                break
            end_index = start_index + len(chunk_words)
            chunk_text = "".join(chunk_words).strip()
            chunk_id = f"{file_name}_Page_{page_no}_Chunk_{chunk_index}"
            chunks_list.append({'chunk_id':chunk_id, 'text':chunk_text, 'page_no':page_no, 'file_name':file_name,'chunk_index':chunk_index, 'start_index':start_index, 'end_index':end_index, "token_estimate": int(len(chunk_words) * 1.3)  })
            if end_index >= len(words):
                break
            index = end_index-overlap_words
            chunk_index+=1
    return chunks_list