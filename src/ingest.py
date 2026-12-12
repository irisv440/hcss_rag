"""
Load documents, split them into chunks, embed them and store them in the vector store.

@author: irisv
"""

from pathlib import Path
from docx import Document
import ollama # import ollama to convert text to embedding
from sentence_transformers import SentenceTransformer

# embedding_model = 'hf.co/CompendiumLabs/bge-base-en-v1.5-gguf'  # baseline: 18/20
embedding_model = 'bge-m3'
hf_model = SentenceTransformer("BAAI/bge-m3")

def chunk_markdown(text):
    """
    Split a markdown text into chunks, one chunk per "## " section.

    The "## " itself is removed by the split, so each chunk starts with its section title.
    Surrounding whitespace and a trailing "---" (horizontal line) are removed.

    text:    the full markdown file as one string
    returns: list of chunks (strings), in the order of the file
    """
    chunks = text.split("\n## ")
    chunks = [chunk.strip().removesuffix("---").strip() for chunk in chunks]
    return chunks

def chunk_docx(doc):
    """
    Split a Word document into chunks: a new chunk starts at every Heading 1 or Heading 2.

    Each chunk starts with its heading, followed by the paragraphs under it, joined with "\\n".
    Paragraphs before the first heading form chunk 0.
    Only doc.paragraphs is read: text in tables (doc.tables) is not included.

    doc:     a python-docx Document
    returns: list of chunks (strings), in the order of the document
    """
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

def build_index(labeled_chunks):
    """
    Add an embedding to every labeled chunk.

    The embedding is computed by Ollama with embedding_model (set at the top of this file)
    from labeled_chunk["text"], and stored under the key "embedding" (a list of numbers).
    The dictionaries are changed in place; the same list is also returned.

    labeled_chunks: list of dictionaries with source, number and text (output of add_label)
    returns:        the same list, each dictionary now also with "embedding"
    """

    for labeled_chunk in labeled_chunks:
        # input for embedding = labeled_chunk["text"] --> 'embedding' will be part of labeled_chunks dictionary
        # labeled_chunk["embedding"] = ollama.embed(model=embedding_model, input= labeled_chunk["text"])['embeddings'][0]
        embedding = hf_model.encode(labeled_chunk["text"]) #. encode returns a numpy array
        labeled_chunk["embedding"] = embedding.tolist()

    return labeled_chunks



def load_and_chunk(data_dir):
    """
    Read every document in data_dir and split it into chunks.

    .md files are split with chunk_markdown, .docx files with chunk_docx.
    README.md gets one extra split: its chunk 7 (Modelling choices) is split per topic
    on "\\n\\n**", and the piece with only the heading is dropped.
    Temporary Word files (names starting with "~$") are skipped;
    any other file type raises NotImplementedError.

    data_dir: Path of the folder with the documents
    returns:  dictionary, file name -> list of chunks (strings)
    """
# chunks_per_document: dictionary, file name -> list of chunks (strings)
# {
#     "design_decisions.md": ["chunk 0", "chunk 1", ...],  # 8 chunks
#     "HCSS_short_sleep_definition_2026-10-30.docx": ["chunk 0", "chunk 1", ...],  # 13 chunks
#     "README.md": ["chunk 0", "chunk 1", ...]  # 17 chunks (12 before splitting chunk 7)
# }
# chunks_per_document["README.md"]     -> list with all chunks of README.md
# chunks_per_document["README.md"][13] -> chunk 13 of README.md (Roster optimisation), one string
    
    chunks_per_document = {}
    
    for path in data_dir.iterdir():
         if path.name.startswith("~$"): # temporary Word file
             continue
         
         if path.suffix == ".md":
            with open(path, "r", encoding="utf-8") as file:
                text = file.read()
            chunks = chunk_markdown(text) # step in between (some README.md chunks contain several topics)
            
            if path.name == "README.md":
                # Split Modelling choices in several chunks
                pieces = chunks[7].split("\n\n**")  # chunk 7 (Modelling choices) per topic
                pieces = pieces[1:]                 # drop piece 0: only the heading "Modelling choices"
                chunks = chunks[:7] + pieces + chunks[8:]

            chunks_per_document[path.name] = chunks
             
         elif path.suffix == ".docx":
             doc = Document(path)
             chunks_per_document[path.name] = chunk_docx(doc)
         else:
             raise NotImplementedError
    
    return chunks_per_document


def add_label(chunks_per_document):
    """
    Turn the chunks of all documents into one list of labeled chunks.

    Each chunk becomes a dictionary with
        source: the file name
        number: the position of the chunk within its document, starting at 0
        text:   the chunk itself
    source and number together identify a chunk, as in eval/questions.py.

    chunks_per_document: dictionary, file name -> list of chunks (output of load_and_chunk)
    returns:             list of dictionaries, one per chunk
    """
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
     
