# HCSS RAG

Ask questions in plain English about the documentation of my project [Human-Centered Shift Scheduling (HCSS)](https://github.com/irisv440/human-centered-shift-scheduling), and get an answer based on that documentation.

This is a small retrieval-augmented generation (RAG) pipeline, written without a RAG framework or vector database, to understand and measure each step. Everything runs locally.
The documents in `data/` were written for the HCSS project itself, so they use its own terms (for example *Strategy B* or *signal A*). These terms are explained in the documents, not in this README.

**Result so far:** for 18 of the 20 test questions, a correct chunk is in the top 3. The generated answers have not been evaluated systematically yet.

## How it works

```text
documents (.md, .docx) -> chunks -> embeddings (bge-m3)
                                          |
question -> embedding -> cosine similarity -> top 3 chunks -> prompt -> llama3.2:3b -> answer
```

1. **Chunking** (`src/ingest.py`): Markdown is split per `##` section, Word documents per Heading 1 or 2. This gives 38 chunks from 3 documents.
2. **Embeddings** (`src/ingest.py`): each chunk is embedded with [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) through sentence-transformers. The embeddings are kept in a Python list.
3. **Retrieval** (`src/retriever.py`): the question is compared with every chunk, using a cosine similarity written out by hand.
4. **Answer** (`src/rag.py`): the 3 best chunks go into the prompt of `llama3.2:3b`, which runs in Ollama. The model is told to use only this context, and to say so when the answer is not in it.

## Getting started

**Requirements:** Python 3.12 and [Ollama](https://ollama.com). The first run downloads bge-m3 from Hugging Face (more than 2 GB).

```bash
git clone https://github.com/irisv440/hcss_rag.git
cd hcss_rag
pip install -r requirements.txt
ollama pull llama3.2:3b
```

Ask a question (Ollama must be running):

```bash
python src/rag.py
```

```text
Question: Why was a mixed model chosen instead of per-worker OLS?
Chatbot response:
A mixed model was chosen instead of per-worker OLS because it "borrows strength across workers and recovered the true parameters better than per-worker OLS". This suggests that the mixed model was able to leverage the collective information from all workers to estimate the parameters more accurately, whereas per-worker OLS relied solely on the individual data from each worker.
Prompt length in tokens: 1595
Sources:
- design_decisions.md chunk 4 - similarity: 0.612
- README.md chunk 13 - similarity: 0.528
- README.md chunk 0 - similarity: 0.469

Question: How much do the workers earn?
Chatbot response:
I don't know how much the workers earn.
Prompt length in tokens: 1289
Sources:
- design_decisions.md chunk 2 - similarity: 0.523
- README.md chunk 14 - similarity: 0.484
- design_decisions.md chunk 7 - similarity: 0.481
```

Measure the retrieval (Ollama is not needed):

```bash
python eval/evaluate.py
```

The embeddings are computed again at every start, so both scripts take a while on a CPU.

## Evaluation

`eval/questions.py` contains 20 questions, written as a user could ask them. For each question it lists the chunks that contain the answer, and the key facts a correct answer must contain.

Retrieval is currently scored with hit rate@k: a question counts as a hit when at least one of its correct chunks is in the top k. `eval/evaluate.py` reports hit rate@1, hit rate@3 and MRR (mean reciprocal rank: the average of 1 / rank of the first correct chunk) for bge-m3; the baseline numbers are not yet reproducible with it (see Next steps). These numbers measure retrieval only, not the generated answers.

| Embedding model | Hit rate@1 | Hit rate@3 | MRR |
|---|---|---|---|
| bge-base-en-v1.5 (baseline) | 14 / 20 | 17 / 20 | not measured yet |
| **bge-m3** | **16 / 20** | **18 / 20** | **0.86** |

With 20 questions, a difference of one or two is small. The other reason for bge-m3 is input length: bge-base-en-v1.5 reads at most 512 tokens; bge-m3 reads up to 8192.

**The two misses**

| Question | Rank of the correct chunk |
|---|---|
| 8. What could the optimiser overlook if nights without sleep are ignored? | 6 |
| 20. What are the endpoints in the project and what do they return? | 8 |

## Limitations

- **Answers are not evaluated yet.** The score above is about retrieval only.
- **A correct chunk does not guarantee a correct answer.** For question 4 ("Why not just run a separate regression for each worker?") the correct chunk is in the top 3, but the model answers "I don't know." When the question uses the wording of the document ("per-worker OLS"), it does answer correctly.
- **The test set is small, and I wrote it myself** while building the pipeline. The score says little about other documents or other users.
- **One split is specific to this data.** The section "Modelling choices" of the HCSS README covers several topics, so it is split further by its position (chunk 7). If that README changes, the split and the chunk numbers in `eval/questions.py` must be checked.
- **Tables in Word documents are not read**, only paragraphs.
- **No stored index.** This is fine for 38 chunks, not for a large collection.

## Next steps

1. Evaluate the answers against the key facts in `eval/questions.py`.
2. Add additional metrics in `eval/evaluate.py`, and make the baseline model selectable, so that every number in the table can be reproduced.
3. Look into the two misses, for example by combining embeddings with keyword search.
4. Store the embeddings, so that they don't need to be computed again at every start.

## Project structure

```text
hcss_rag/
├── data/                # the documents: a copy of the HCSS README, design decisions, short sleep definition
├── eval/
│   ├── evaluate.py      # measures retrieval: hit rate@1, hit rate@3 and MRR
│   └── questions.py     # 20 questions with correct chunks and key facts
├── src/
│   ├── ingest.py        # load, chunk and embed the documents
│   ├── retriever.py     # cosine similarity and top 3
│   └── rag.py           # prompt and answer
└── requirements.txt
```

All HCSS data is synthetic: the documents contain no information about real workers.
