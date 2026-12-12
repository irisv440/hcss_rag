"""
Question set to measure retrieval (step 4) and answers (step 7).

nr:             question number
question:       the question, as a user could ask it
correct_chunks: list of tuples (source, number), the chunks that contain the answer;
                source and number have the same meaning as in labeled_chunks (src/ingest.py)
key_facts:      list of strings, the 1 to 3 facts a correct answer must contain;
                taken only from correct_chunks (step 7, 11 December 2026)

Chunk numbers match the chunking with README chunk 7 split per topic (step 5, 4 December 2026).
@author: irisv
"""

# file names, as in labeled_chunk["source"]
design_decisions = "design_decisions.md"
short_sleep = "HCSS_short_sleep_definition_2026-10-30.docx"
readme = "README.md"

questions = [
    {"nr": 1, "question": "How much time off must there be between two shifts of the same person?",
     "correct_chunks": [(design_decisions, 7), (readme, 13)],
     "key_facts": ["At least 11 hours of rest between (worked) shifts."]},
    {"nr": 2, "question": "How can I see that someone was swapped to another team?",
     "correct_chunks": [(design_decisions, 7)],
     "key_facts": ["assigned_team[i, d] records the team a worker is assigned to on a given day.",
                   "A swap is assigned_team[i, d] != home_team[i]; this inequality is itself the record of the swap."]},
    {"nr": 3, "question": "Why can't two colleagues trade shifts in the model?",
     "correct_chunks": [(design_decisions, 7)],
     "key_facts": ["Shift swap requests between two workers happen after the roster is published.",
                   "They belong to rerostering, which is out of scope for now.",
                   "The model only handles off requests: submitted before the roster is built, by a single worker."]},
    {"nr": 4, "question": "Why not just run a separate regression for each worker?",
     "correct_chunks": [(design_decisions, 4)],
     "key_facts": ["The mixed model borrows strength across workers.",
                   "It recovered the true parameters better than per-worker OLS."]},
    {"nr": 5, "question": "How many supervisors are there in a team?",
     "correct_chunks": [(design_decisions, 2)],
     "key_facts": ["Each team has 1 supervisor."]},
    {"nr": 6, "question": "How many nights of sleep data are there in total?",
     "correct_chunks": [(short_sleep, 1), (short_sleep, 6)],
     "key_facts": ["2,520 nights."]},
    {"nr": 7, "question": "Can the generator produce blank nights, and if so, how?",
     "correct_chunks": [(short_sleep, 7)],
     "key_facts": ["Yes: if the drawn duration is 0 hours or less, the night becomes a blank night (no_main_sleep_episode = True).",
                   "A blank night is not a separate process but the far left tail of the same normal distribution (latent_duration + shift_effect + N(0, σ)).",
                   "Currently negligible: a draw of 0 hours or less is about 5–6 standard deviations below the mean, so there are 0 blank nights in the current data."]},
    {"nr": 8, "question": "What could the optimiser overlook if nights without sleep are ignored?", # difficult
     "correct_chunks": [(short_sleep, 8)],
     "key_facts": ["The roster score K (expected short nights), built on the conditional probability, does not include the risk of blank nights.",
                   "An optimiser would then not penalise rosters that cause blank nights."]},
    {"nr": 9, "question": "Why does version 1 leave out the chance of a blank night when it calculates the probability of a short night?",
     "correct_chunks": [(short_sleep, 10), (design_decisions, 5)],
     "key_facts": ["The current data contain no nights without a main sleep episode, so that part cannot be estimated per worker (it would always be 0).",
                   "Option B would add code that cannot be checked against the current data.",
                   "The two-part model (option B) is recorded as the path for version 2."]},
    {"nr": 10, "question": "Does anyone work only nights in the optimised roster?",
     "correct_chunks": [(readme, 13)],
     "key_facts": ["Yes, for example W012 works only night shifts for the whole cycle.",
                   "The solver specialises: it gives night shifts to the workers for whom nights cost the least sleep compared with other workers."]},
    {"nr": 11, "question": "Why can some requests for a free day never be granted?",
     "correct_chunks": [(readme, 13), (design_decisions, 7)],
     "key_facts": ["Day-off requests on a working day of the home team cannot be granted.",
                   "Total demand (630 shifts per cycle) equals total capacity (30 workers × 21 shifts under the 168-hour cap), so there is no one to fill in."]},
    {"nr": 12, "question": "How much better is the new roster than the old one?",
     "correct_chunks": [(readme, 0), (readme, 13)],
     "key_facts": ["The objective is 28.6 % lower than that of the historical roster (51 534 versus 72 222).",
                   "Total sleep loss is 13 % lower.",
                   "About two thirds of the gain comes from the penalty: expected short nights are spread more evenly across workers."]},
    {"nr": 13, "question": "What happens during the import if the database is only half filled?",
     "correct_chunks": [(readme, 4)],
     "key_facts": ["If only some tables are populated, the load script aborts the import with an error."]},
    {"nr": 14, "question": "Why is the online API sometimes slow at first?",
     "correct_chunks": [(readme, 6)],
     "key_facts": ["Azure Container Apps scales to zero when idle (--min-replicas 0).",
                   "So the first request after a quiet period can take a few seconds."]},
    {"nr": 15, "question": "Am I allowed to reuse this code?",
     "correct_chunks": [(readme, 16)],
     "key_facts": ["The code is under the MIT license."]},
    {"nr": 16, "question": "What is the advantage of using synthetic data in this project?",
     "correct_chunks": [(design_decisions, 1), (readme, 14)],
     "key_facts": ["The latent (true) parameters are stored separately from the data the application and evaluator use.",
                   "So it can be checked whether the evaluator recovers the true parameters, without the evaluator ever reading them."]},
    {"nr": 17, "question": "When is a proposed roster seen as extrapolation?",
     "correct_chunks": [(design_decisions, 6), (readme, 13)],
     "key_facts": ["When it contains shift transitions or block lengths that do not occur in the historical roster.",
                   "A boundary block longer than any historical block of that shift also counts as unseen.",
                   "Reason: the sleep model has never seen those patterns; its estimates are only supported for patterns in the historical data."]},
    {"nr": 18, "question": "How is the Sleep Regularity Index calculated?",
     "correct_chunks": [(readme, 10)],
     "key_facts": ["Sleep and wake states are compared minute by minute, 24 hours apart.",
                   "The timeline starts at 00:00 on the day before the first sleep_date (a context day), so sleep starting the evening before is included.",
                   "At least two days are needed; with fewer, the endpoint returns a 422."]}, # SRI
    {"nr": 19, "question": "How do you start the project with Docker?",
     "correct_chunks": [(readme, 3)],
     "key_facts": ["Create api/.env from api/.env.example (DB_NAME=shift_scheduling, DB_USER=postgres, a password of your choice).",
                   "From the project root, run: docker compose --env-file api/.env up -d --build",
                   "Compose starts three services: db (PostgreSQL 18, host port 5433), seed (loads the CSV data, then exits) and api (FastAPI, port 8000)."]},
    {"nr": 20, "question": "What are the endpoints in the project and what do they return?",
     "correct_chunks": [(readme, 5)],
     "key_facts": ["Data per worker: GET /workers, /sleep/{worker_id}, /roster/{worker_id} (worker data, sleep records, shifts).",
                   "Sleep analyses per worker: sleep summaries (overall and per linked shift), shifts joined with sleep, shift-sleep analysis and the Sleep Regularity Index.",
                   "GET /roster-comparison (historical versus candidate roster, precomputed) and /roster-comparison/table (the same as a plain-text table)."]},
]
