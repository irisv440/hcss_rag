# -*- coding: utf-8 -*-
"""
Evaluates the generation dimension of RAG by correctness against the key facts.

@author: irisv
"""

from pathlib import Path
import sys
import pandas as pd

# makes the files in src importable from the folder eval
sys.path.insert(0, str(Path(__file__).parent.parent/"src")) # ingest, rag and retriever

from ingest import load_and_chunk, add_label, build_index
from rag import answer
from questions import questions

path = Path(__file__).parent.parent/"data"

# Build the index once, before the loop: the same for every question and every run
chunks_per_document = load_and_chunk(path)
labeled_chunks = add_label(chunks_per_document)
labeled_chunks = build_index(labeled_chunks)

seeds = [1, 2, 3] # one run per seed: 20 questions x 3 = 60 answers

answers = [] # one dictionary per answer: 20 questions x 3 seeds = 60 dictionaries

for q in questions: # questions = a list of dictionaries []
    for seed in seeds:
        prompt, response, results = answer(q["question"], labeled_chunks, seed=seed, temperature=0.2)
        answer_text = response['message']['content']
        prompt_length = response['prompt_eval_count']
        
        # The 3 retrieved chunks, as (source, number) to compare with correct_chunks (retrieval part)
        retrieved_chunks = []
        for labeled_chunk, similarity in results:
            retrieved_chunks.append((labeled_chunk["source"], labeled_chunk["number"]))
        
        answers.append({
            "nr": q["nr"],
            "question": q["question"],
            "seed": seed,
            "answer": answer_text,
            "key_facts": q["key_facts"],
            "retrieved_chunks": retrieved_chunks,
            "correct_chunks": q["correct_chunks"],
            "prompt_length": prompt_length,          
        })
        
        print("Question", q["nr"], "- seed", seed, "- done") # shows the progress

# Save the 60 answers to Excel, to judge correctness by hand
answers_table = pd.DataFrame(answers) # turn into a pd table: one row per answer, one column per key

print(answers_table.head()) # check before changing the format

# lists don't fit well in an Excel cell: write them as text
answers_table["key_facts"] = answers_table["key_facts"].apply(lambda facts: "\n".join(facts))
answers_table["retrieved_chunks"] = answers_table["retrieved_chunks"].astype(str)
answers_table["correct_chunks"] = answers_table["correct_chunks"].astype(str)

output_path = Path(__file__).parent / "answers_seeds_1_2_3.xlsx" # path and filename
answers_table.to_excel(output_path, index=False)
print("Saved", len(answers_table), "answers to", output_path)