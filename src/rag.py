"""
Retrieval + prompt + LLM call: answer a question based on the retrieved chunks.
"""
from pathlib import Path
import ollama

from ingest import load_and_chunk, add_label, build_index
from retriever import retrieve


language_model =  'llama3.2:3b'

def answer(question, labeled_chunks, seed=None, temperature=0):
    # Retrieval: the 3 most similar chunks, as tuples (labeled_chunk, similarity)
    results = retrieve(question, labeled_chunks) # get similarities
    
    # context: the text of the 3 chunks, one after the other
    chunk_texts = []
    for labeled_chunk, similarity in results:
        chunk_texts.append(labeled_chunk["text"])
    context = "\n\n".join(chunk_texts)
    
    # Prompt: instruction and context
    prompt = (
        "Answer the question using only the context below. "
        "The context may use different words than the question. "
        "If the context contains relevant information, give the answer directly. "
        "Only if the context contains nothing relevant, say that you do not know. \n\n"
        f"Context:\n{context}\n\n"
    )
    
    # temperature 0: always pick the most likely token, so answers are (nearly) reproducible, temperature >>: more variation
    # 0.2: a little variation between runs, but still mostly the most likely tokens (usual for factual tasks: 0 to 0.3); used by eval/eval_answer_questions.py
    # num_ctx: context window in tokens (prompt + answer); a prompt that does not fit is cut off silently
    options = {'temperature': temperature, 'num_ctx': 8192} # options dictionary
    if seed is not None:
        options['seed'] = seed

    response = ollama.chat(
        model = language_model,
        messages = [
            {'role': 'system', 'content': prompt},
            {'role': 'user', 'content': question}],  # user question
        options=options)

    
    return prompt, response, results # return results (results = retrieve()) on the retrieval along with prompt and response

if __name__ == "__main__": # Build the index, ask a question and print the answer 
    
    path = Path(__file__).parent.parent / "data"
    chunks_per_document = load_and_chunk(path)
    
    # Add labels
    labeled_chunks = add_label(chunks_per_document)
    # Add an embedding to every labeled chunk:
    labeled_chunks = build_index(labeled_chunks)
    
    question = input("Question: ")
    prompt, response, results = answer(question, labeled_chunks) # prompt = instruction + context, without the question

    # Print the response and results

    print('Chatbot response:')
    print(response['message']['content'])
    length = response['prompt_eval_count']
    print("Prompt length in tokens:", length)
    
    # Results
    print("Sources:")
    for labeled_chunk, similarity in results:
        print("-", labeled_chunk["source"], "chunk", labeled_chunk["number"], "- similarity:", round(similarity, 3))

