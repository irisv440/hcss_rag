# -*- coding: utf-8 -*-
"""
Evaluates the retrieval dimension of RAG with hit rate@1, hit rate@3 and mean reciprocal rank (MRR).

@author: irisv
"""

from pathlib import Path
import sys

# makes the files in src importable from the folder eval
sys.path.insert(0, str(Path(__file__).parent.parent/"src"))

from ingest import load_and_chunk, add_label, build_index
from retriever import retrieve
from questions import questions

path = Path(__file__).parent.parent/"data"


# Load the data and prepare the chunks
chunks_per_document = load_and_chunk(path)

# Gives the chunks a label pointing to its place in the document
labeled_chunks = add_label(chunks_per_document)
# Creates the embedding for each labeled chunk. Labeled chunks is a list of dictionaries (one dict per chunk)
labeled_chunks = build_index(labeled_chunks)

print(len(labeled_chunks)) # expected: 38
print(len(questions)) # expected: 20

ranks = [] # per question: the place of the first correct chunk among all 38

for q in questions:

    # top_k = len(labeled_chunks) makes sure all 38 chunks are returned, from best to worst: one retrieve call per question
    all_results = retrieve(q["question"], labeled_chunks, top_k=len(labeled_chunks)) # (labeled_chunk, similarity) pairs

    # place of the first correct chunk; start=1 because a rank starts at 1, not at 0 like Python indexing
    rank = None
    for place_in_ranking, (labeled_chunk, similarity) in enumerate(all_results, start=1):
        retrieved_chunk = (labeled_chunk["source"], labeled_chunk["number"]) # source (file) and number of the chunk, as a tuple
        if retrieved_chunk in q["correct_chunks"]:
            rank = place_in_ranking # starts at 1 
            break
    ranks.append(rank)

    found = rank <= 3 # found: at least one correct chunk in the top 3
    print("Question", q["nr"], "- correct chunk in top 3:", found, "-", q["question"])

    if not found:
        for labeled_chunk, similarity in all_results[:3]: # the top 3 that was retrieved instead
            print("   retrieved:", labeled_chunk["source"], labeled_chunk["number"], round(similarity, 3))
        print("   correct:  ", q["correct_chunks"])
        similarity_correct = all_results[rank - 1][1] # rank -1, because all_results is zero-based.
        print("   place of the correct chunk:", rank, "- similarity:", round(similarity_correct, 3))

num_found = sum(r <= 3 for r in ranks)
print("Correct chunk in top 3:", num_found, "of", len(questions))

hit1 = sum(r <= 1 for r in ranks) / len(questions)
hit3 = num_found / len(questions)
mrr = sum(1 / r for r in ranks) / len(questions)

print("Hit rate@1:", round(hit1, 2))
print("Hit rate@3:", round(hit3, 2))
print("MRR:", round(mrr, 2))
