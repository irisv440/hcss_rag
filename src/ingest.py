"""
Load documents, split them into chunks, embed them and store them in the vector store.

@author: irisv
"""

from pathlib import Path
from docx import Document
import ollama # import ollama to convert text to embedding

embedding_model = 'hf.co/CompendiumLabs/bge-base-en-v1.5-gguf'

def chunk_markdown(text):
    """            """
    chunks = text.split("\n## ")
    chunks = [chunk.strip().removesuffix("---").strip() for chunk in chunks]
    return chunks

def chunk_docx(doc):
    """            """
    chunks = []
    chunk = []
    for paragraph in doc.paragraphs:
        if paragraph.style.name == 'Heading 1' or paragraph.style.name == 'Heading 2':
            chunks.append("\n".join(chunk)) # append the full chunk, as one string, to the list chunks
            chunk = [paragraph.text]
        else:
            chunk.append(paragraph.text) # append text to list 'chunk'
    chunks.append("\n".join(chunk))
    return chunks

def build_index(labeled_chunks): # todo: embeddings
    """            
    
    """
 
    #- labeled_chunks[0] is de eerste dictionary.
    #- labeled_chunks[0]["text"] is de tekst van die chunk.
    for labeled_chunk in labeled_chunks:
        # input for embedding = labeled_chunk["text"] --> 'embedding' will be part of labeled_chunks dictionary
        labeled_chunk["embedding"] = ollama.embed(model=embedding_model, input= labeled_chunk["text"])['embeddings'][0]



    return labeled_chunks



def load_and_chunk(data_dir):
    """
    
    
    
    """
# chunks_per_document: dictionary, file name -> list of chunks (strings)
# {
#     "design_decisions.md": ["chunk 0", "chunk 1", ...],  # 8 chunks
#     "HCSS_short_sleep_definition_2026-10-30.docx": ["chunk 0", "chunk 1", ...],  # 13 chunks
#     "README.md": ["chunk 0", "chunk 1", ...]  # 12 chunks
# }
# chunks_per_document["README.md"]     -> list with all chunks of README.md
# chunks_per_document["README.md"][8]  -> chunk 8 of README.md, one string
    
    chunks_per_document = {}
    
    for path in data_dir.iterdir():
         if path.name.startswith("~$"): # temporary Word file
             continue
         if path.suffix == ".md":
             with open(path, "r", encoding="utf-8") as file:
                 text = file.read()
             chunks_per_document[path.name] = chunk_markdown(text)
         elif path.suffix == ".docx":
             doc = Document(path)
             chunks_per_document[path.name] = chunk_docx(doc)
         else:
             raise NotImplementedError
    
    return chunks_per_document


def add_label(chunks_per_document):
    """            """
    labeled_chunks = [] # list of all chunks, each chunk as a dictionary with source, number within the document and its content
    
    for source, chunks in chunks_per_document.items():
        #labeled_chunk = {}
        for i, chunk in enumerate(chunks):
            labeled_chunk = {"source": source, "number": i, "text": chunk}
            labeled_chunks.append(labeled_chunk)
    
    return labeled_chunks


if __name__ == "__main__":
    
    path = Path(__file__).parent.parent/"data"
    
    chunks_per_document = load_and_chunk(path)
    
    for source, chunks in chunks_per_document.items():
        # len(chunk) = amount of characters in the chunk (chunk is a string)
        print(source, '***------------------***', len(chunks)) # file name, nr of chunks
        for i, chunk in enumerate(chunks):
            print(i, len(chunk), len(chunk.split()), chunk[:40].replace("\n", " ")) # number, characters, words, preview
    
    labeled_chunks = add_label(chunks_per_document)
    
    labeled_chunks_with_embedding = build_index(labeled_chunks)
     
