"""
Retrieval + prompt + LLM call: answer a question based on the retrieved chunks.
"""
from pathlib import Path
import ollama

from ingest import load_and_chunk, add_label, build_index
from retriever import retrieve


language_model =  'llama3.2:3b'

def answer(question, labeled_chunks):
    # Retrieval: the 3 most similar chunks, as tuples (labeled_chunk, similarity)
    results = retrieve(question, labeled_chunks) # get similarities
    
    # context: the text of the 3 chunks, one after the other
    chunk_texts = []
    for labeled_chunk, similarity in results:
        chunk_texts.append(labeled_chunk["text"])
    context = "\n\n".join(chunk_texts)
    
    # Prompt: instruction, context and question
    prompt = (
        "Answer the question using only the context below. "
        "If the answer is not in the context, say that you do not know. \n\n"
        f"Context:\n{context}\n\n"
              
    )


    response = ollama.chat(
        model = language_model,
        messages = [
            {'role': 'system', 'content': prompt},
            {'role': 'user', 'content': question}]) # user question
    
    return prompt, response

if __name__ == "__main__": # Build database and prints the 
    
    path = Path(__file__).parent.parent / "data"
    chunks_per_document = load_and_chunk(path)
    
    # Add labels
    labeled_chunks = add_label(chunks_per_document)
    # Add an embedding to every labeled chunk:
    labeled_chunks = build_index(labeled_chunks)
    
    question = input("Question: ")
    prompt, response = answer(question, labeled_chunks) # returns the prompt above, including question

    # Print respons from the chatbot
    print('Chatbot response:')
    print(response['message']['content'])
    length = response['prompt_eval_count']
    print(length)

