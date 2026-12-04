"""
Question set to measure retrieval (step 4).

nr:             question number
question:       the question, as a user could ask it
correct_chunks: list of tuples (source, number), the chunks that contain the answer;
                source and number have the same meaning as in labeled_chunks (src/ingest.py)
@author: irisv
"""

# file names, as in labeled_chunk["source"]
design_decisions = "design_decisions.md"
short_sleep = "HCSS_short_sleep_definition_2026-10-30.docx"
readme = "README.md"

questions = [
    {"nr": 1, "question": "How much time off must there be between two shifts of the same person?",
     "correct_chunks": [(design_decisions, 7), (readme, 13)]},
    {"nr": 2, "question": "How can I see that someone was swapped to another team?",
     "correct_chunks": [(design_decisions, 7)]},
    {"nr": 3, "question": "Why can't two colleagues trade shifts in the model?",
     "correct_chunks": [(design_decisions, 7)]},
    {"nr": 4, "question": "Why not just run a separate regression for each worker?",
     "correct_chunks": [(design_decisions, 4)]},
    {"nr": 5, "question": "How many supervisors are there in a team?",
     "correct_chunks": [(design_decisions, 2)]},
    {"nr": 6, "question": "How many nights of sleep data are there in total?",
     "correct_chunks": [(short_sleep, 1), (short_sleep, 6)]},
    {"nr": 7, "question": "Can the generator produce blank nights, and if so, how?",
     "correct_chunks": [(short_sleep, 7)]},
    {"nr": 8, "question": "What could the optimiser overlook if nights without sleep are ignored?", # difficult
     "correct_chunks": [(short_sleep, 8)]},
    {"nr": 9, "question": "Why does version 1 leave out the chance of a blank night when it calculates the probability of a short night?",
     "correct_chunks": [(short_sleep, 10), (design_decisions, 5)]},
    {"nr": 10, "question": "Does anyone work only nights in the optimised roster?",
     "correct_chunks": [(readme, 13)]},
    {"nr": 11, "question": "Why can some requests for a free day never be granted?",
     "correct_chunks": [(readme, 13), (design_decisions, 7)]},
    {"nr": 12, "question": "How much better is the new roster than the old one?",
     "correct_chunks": [(readme, 0), (readme, 13)]},
    {"nr": 13, "question": "What happens during the import if the database is only half filled?",
     "correct_chunks": [(readme, 4)]},
    {"nr": 14, "question": "Why is the online API sometimes slow at first?",
     "correct_chunks": [(readme, 6)]},
    {"nr": 15, "question": "Am I allowed to reuse this code?",
     "correct_chunks": [(readme, 16)]},
    {"nr": 16, "question": "What is the advantage of using synthetic data in this project?",
     "correct_chunks": [(design_decisions, 1), (readme, 14)]},
    {"nr": 17, "question": "When is a proposed roster seen as extrapolation?",
     "correct_chunks": [(design_decisions, 6), (readme, 13)]},
    {"nr": 18, "question": "How is the Sleep Regularity Index calculated?",
     "correct_chunks": [(readme, 10)]}, # SRI
    {"nr": 19, "question": "How do you start the project with Docker?",
     "correct_chunks": [(readme, 3)]},
    {"nr": 20, "question": "What are the endpoints in the project and what do they return?",
     "correct_chunks": [(readme, 5)]},
]
