"""Retrieve the most relevant chunks from the vector store for a query."""

import ollama

from ingest import embedding_model, hf_model


def cosine_similarity(a, b):
    # a and b: two embeddings (lists of 1024 numbers)
    # dot_product: each number of a times the number at the same position in b, all added up
    dot_product = sum([x * y for x, y in zip(a, b)])
    # norm_a and norm_b: the length of each embedding.
    # Dividing by them means that only the direction counts, not the length.
    norm_a = sum([x ** 2 for x in a]) ** 0.5
    norm_b = sum([y ** 2 for y in b]) ** 0.5
    return dot_product / (norm_a * norm_b)


def retrieve(query, labeled_chunks, top_k=3):
    # convert the question (query) to an embedding, with the same model as the chunks
    #query_embedding = ollama.embed(model=embedding_model, input=query)['embeddings'][0]
    query_embedding_array = hf_model.encode(query)
    query_embedding = query_embedding_array.tolist()

    # compare the question with every chunk
    similarities = [] # list of tuples (labeled_chunk, similarity)
    for labeled_chunk in labeled_chunks:
        similarity = cosine_similarity(query_embedding, labeled_chunk["embedding"])
        similarities.append((labeled_chunk, similarity))
    # Sort by similarity (descending, to get the highest scores at the beginning of the list)
    similarities.sort(key=lambda x: x[1], reverse=True) # ? key=lambda x: x[1], ? neem van elk element het tweede onderdeel
    
    # Return the top N most relevant chunks:
    return similarities[:top_k] # top 3 (chunk, similarity) pairs


if __name__ == "__main__":

     from pathlib import Path
     from ingest import load_and_chunk, add_label, build_index

     path = Path(__file__).parent.parent/"data"

     chunks_per_document = load_and_chunk(path)

     labeled_chunks = add_label(chunks_per_document) # list of dictionaries: source, number (index in document), text
     labeled_chunks = build_index(labeled_chunks)

     query = "How many supervisors are there in a team?" # question 5: design_decisions.md 2

     results = retrieve(query, labeled_chunks) # list of 3 tuples (labeled_chunk, similarity)
     print(results)

     for labeled_chunk, similarity in results:
         print(labeled_chunk["source"], labeled_chunk["number"], round(similarity, 3))