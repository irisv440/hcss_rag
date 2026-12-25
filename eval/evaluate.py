# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 16:30:26 2026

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

num_found = 0

for q in questions:
    
    # question = questions[q]
    results = retrieve(q["question"], labeled_chunks) # Question & 'database' labeled_chunks as input
    
    found = False
    
    for labeled_chunk, similarity in results: # 3 results
        retrieved_chunk = (labeled_chunk["source"], labeled_chunk["number"])
        if retrieved_chunk in q["correct_chunks"]:
            found = True
    
    # If one of the correct chunks is found, 'found' stays True and 1 is added to num_found
    if found:
        num_found += 1
    print("Question", q["nr"], "- correct chunk in top 3:", found, "-", q["question"])
    
    if not found:
        for labeled_chunk, similarity in results:
            print("   retrieved:", labeled_chunk["source"], labeled_chunk["number"], round(similarity, 3))
        print("   correct:  ", q["correct_chunks"])
        
        # all 38 chunks, from best to worst
        all_results = retrieve(q["question"], labeled_chunks, top_k=len(labeled_chunks)) # ranked results
          
        for place, result in enumerate(all_results, start=1):
            labeled_chunk = result[0]
            similarity = result[1] 
            retrieved_chunk = (labeled_chunk["source"], labeled_chunk["number"])
            if retrieved_chunk in q["correct_chunks"]:
                print("   place of the correct chunk:", place, "- similarity:", round(similarity, 3))

print("Correct chunk in top 3:", num_found, "of", len(questions))

ranks = []
for q in questions:
    results = retrieve(q["question"], labeled_chunks, top_k=len(labeled_chunks))
    for rank, (chunk, _) in enumerate(results, start=1): # index -> start=1 : rank needs to start at 1, not zero-based like usual python-indexing.
        if (chunk["source"], chunk["number"]) in q["correct_chunks"]:
            ranks.append(rank)
            break

hit1 = sum(r <= 1 for r in ranks) / len(questions)
hit3 = sum(r <= 3 for r in ranks) / len(questions)
mrr = sum(1 / r for r in ranks) / len(questions)

print("Hit rate@1:", round(hit1, 2))
print("Hit rate@3:", round(hit3, 2))
print("MRR:", round(mrr, 2))
