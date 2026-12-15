from chunker import get_chunks_from_doc

pdf_file_paths= [r'C:\Users\Admin\Desktop\not.pdf', r'C:\Users\Admin\Desktop\Profile\Mohit_Gupta_Resume.pdf']

chunks = get_chunks_from_doc(pdf_file_paths)
print(len(chunks))
print(chunks[:3])