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


# Load the data en prepare the chunks
chunks_per_document = load_and_chunk(path)

# Gives the chunks a label pointing to its place in the document
labeled_chunks = add_label(chunks_per_document)
# Creates the embedding for each labeled chunk. Labeled chunks is a list of dictionaries (one dict per chunk)
labeled_chunks = build_index(labeled_chunks)

print(len(labeled_chunks)) # expected: 33
print(len(questions)) # expected: 20

num_found = 0

for q in questions:
    
    #question = questions[q]
    results = retrieve(q["question"], labeled_chunks) # Question & 'database' labeled_chunks as input
    
    found = False
    
    for labeled_chunk, similarity in results: # 3 results
        retrieved_chunk = (labeled_chunk["source"], labeled_chunk["number"])
        if retrieved_chunk in q["correct_chunks"]:
            found = True
    
    # If one of the correct chunks is found, 'found' stays True and 1 is added to num_found
    if found:
        num_found += 1
    #print(q['nr'], found)
    print("Question", q["nr"], "- correct chunk in top 3:", found, "-", q["question"])
    
    if not found:
        for labeled_chunk, similarity in results:
            print("   retrieved:", labeled_chunk["source"], labeled_chunk["number"], round(similarity, 3))
        print("   correct:  ", q["correct_chunks"])
        
        # all 33 chunks, from best to worst
        all_results = retrieve(q["question"], labeled_chunks, top_k=33)
          
        for place, result in enumerate(all_results, start=1):
            labeled_chunk = result[0]
            similarity = result[1]
            retrieved_chunk = (labeled_chunk["source"], labeled_chunk["number"])
            if retrieved_chunk in q["correct_chunks"]:
                print("   place of the correct chunk:", place, "- similarity:", round(similarity, 3))

print(num_found)


  # - results[0]: the best chunk, results[0][0] is de dictionary, results[0][1] sim score
  # - results[1]: the second best
  # - results[2]: the third best
# questions: list of 20 dictionaries, one per question
# [
#     {"nr": 1,
#      "question": "How much time off must there be between two shifts of the same person?",
#      "correct_chunks": [("design_decisions.md", 7), ("README.md", 8)]},
#     {"nr": 2,
#      "question": "How can I see that someone was swapped to another team?",
#      "correct_chunks": [("design_decisions.md", 7)]},
#     ...
# ]
# In the loop, question is one of these dictionaries. For question 1:
# question["nr"]              -> 1
# question["question"]        -> the text of the question
# question["correct_chunks"]  -> list of tuples (source, number)

# ● De telling, onder de twee prints in evaluate.py:

#   1. Maak een teller: num_found = 0
#   2. Loop over questions, met question als naam voor elk element.
#   3. In die loop:
#      - results = retrieve(question["question"], labeled_chunks)
#      - found = False
#   4. Daarbinnen een tweede loop: for labeled_chunk, similarity in results:
#      - Maak retrieved_chunk = (labeled_chunk["source"], labeled_chunk["number"])
#      - Zit retrieved_chunk in question["correct_chunks"]? Zet dan found = True.
#   5. Na de binnenste loop, maar nog in de buitenste:
#      - Is found waar, tel dan 1 op bij num_found.
#      - Print question["nr"] en found.
#   6. Na beide loops: print num_found.