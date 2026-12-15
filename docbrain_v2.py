import pypdf as pdf
import os
from dotenv import load_dotenv
import argparse
from google import genai
from google.genai import types

def extract_text_from_pdf(file_path):
    reader = pdf.PdfReader(file_path)
    doc_text = ""
    for i, page in enumerate(reader.pages, start=1):
        doc_text += f"\n[Page {i}]\n{page.extract_text() or ''}"
    return doc_text


load_dotenv()  # Load environment variables from .env file
api_key = os.getenv("GEMINI_API_KEY")
system_prompt = f"""
Yout main task is to answer questions about the content of the PDF document. You should only use the provided
Text/DOC content to answer the questions. If the answer is not present in the document, you should respond with "I don't know".

The content of the PDF is provided as `PDF_TEXT` variable which is of formate [PageNo.][Text] . 
You should not make up any information or provide answers that are not supported by the content of the PDF.
The question asked by user will be provided as `USER_QUESTION` variable. 

You should provide a concise and accurate answer based on the content of the PDF and add the citation of the page number from which the answer was derived. 
If the answer is not present in the document, you should respond with "I don't know". 

Output Rule [To be strictly followed]: 
- The answer should be in the form of "Answer: <your answer> (Page No. <page number>)" only if the answer is present in the document.
- If the answer is not present in the document or final result is `I don't know`, you should respond with "I don't know" and no citation of page number should be added.
- The answer should be concise and accurate, and should not exceed 150 words.


"""

llm_client = genai.Client(api_key=api_key)


parser = argparse.ArgumentParser(description="Process some integers.")
parser.add_argument("--file", type=str, help="Path to the PDF file")
args = parser.parse_args()
file_path = args.file
print(f"File path: {file_path}")

#read pdf
pdf_content = extract_text_from_pdf(file_path)

while True:
    user_input = input("Ask about your document (or type 'exit' to quit): ")
    if user_input.lower() == 'exit':
        break
    prompt = f"PDF_TEXT: {pdf_content}\nUSER_QUESTION: {user_input}"
    try:
        interaction = llm_client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            generation_config={"thinking_level": "low"},
            system_instruction=system_prompt,
            timeout=60
        )
        print(interaction.output_text)
    except Exception as e:
        print(f"An error occurred: {e}")
