# Design decisions

A short record of the main design choices in this project: what was chosen, why, and which alternatives were set aside.

---

## 1. Synthetic data

**Decision:** All workers, rosters and sleep data are synthetic. The latent ground-truth parameters (`latent_sleep_profiles.csv`) are stored separately from the data the application and evaluator may use (`worker_profiles.csv`).

**Why:** The separation makes it possible to check whether the evaluator recovers the true parameters, without the evaluator ever reading them. Apart from the data generator, only `validation/` reads the latent truth.

---

## 2. Historical roster

**Decision:** 30 workers (18 operators, 8 senior operators, 4 supervisors) in four teams (A: 8, B: 8, C: 7, D: 7). Each team has 1 supervisor and 2 senior operators. Teams follow a 28-day cycle, 7 early, 2 off, 7 late, 2 off, 7 night, 3 off, with offsets of 7 days. Each day exactly one team works early, one late, one night, and one is off.

**Why:** This is a simple, realistic rotating roster, and the fixed role mix per team guarantees role coverage on every shift.

---

## 3. Linking sleep to shifts

**Decision:** Each night is linked to one shift type: Early if the next day is an early shift; otherwise Night if the previous day was a night shift; otherwise Late if the previous day was a late shift; otherwise Off. Assumptions at the roster boundaries: the day before the roster is not late or night, and the date after the roster is not early.

**Why:** The same rule is used in the generator, the evaluator (`evaluator/linkage.py`) and the scheduler model, so all three components interpret a roster in the same way.

---

## 4. Estimating personal sleep parameters

**Decision:** A linear mixed model (statsmodels `MixedLM`) with a random intercept and random slopes for early, late and night. Per-worker means come from fixed effects plus individual deviations. OLS cell means per worker are kept as a baseline. The residual SD is estimated per worker (`sigma_hours`).

**Why:** The mixed model borrows strength across workers and recovered the true parameters better than per-worker OLS. Per-worker residual SD clearly outperformed a shared SD in recovery.

**Set aside for now:** Modelling the residual variance inside the model (mixed-effects location-scale models) is a possible v2.

---

## 5. Short-sleep probability

**Decision:** The intended definition is the overall probability of a short night, including nights without a main sleep episode. Version 1 implements only the duration part, reported explicitly as `p_short_given_main_sleep`.

**Why:** The current data contain no nights without a main sleep episode, so that part cannot be estimated per worker yet.

---

## 6. Validity flag

**Decision:** Allowed shift transitions and block lengths are derived from `data/historical_assignments.csv`. A candidate roster that contains unseen transitions or block lengths is flagged as extrapolation. A boundary block that is longer than any historical block of that shift also counts as unseen.

**Why:** The evaluator's estimates are only supported for patterns that occur in the historical data.

---

## 7. Scheduling model (CPMpy)

**Decisions (version 1):**
- `shifts[i, d]` is an integer variable (0 = off, 1 = early, 2 = late, 3 = night), so each worker has exactly one shift per day by modelling choice.
- `assigned_team[i, d]` records the team a worker is assigned to on a given day. A channeling constraint links it to `shifts`.
- Role coverage per shift: at least 1 supervisor, 2 senior operators and 4 operators.
- Each working team has its fixed size every day (A: 8, B: 8, C: 7, D: 7).
- At least 11 hours of rest between worked shifts.
- At most 7 consecutive working days, and 2 days off after 7 consecutive working days.
- At most 168 hours per 28-day cycle (42 hours per week). The contract is 38 hours per week; the difference is compensated outside the roster.
- Worker preferences are modelled as **off requests**: a worker asks in advance not to work a specific shift type, or not to work at all, on a specific day. Asking to get a specific shift is not implemented.
- Off requests are soft: each violated request adds a penalty to the objective.

**Why off requests:** They are submitted before the roster is built, involve a single worker, and fit naturally into the optimisation. Shift swap requests between two workers happen after publication and belong to rerostering, which is out of scope for now.

### Objective

**Decision:** The solver minimises total sleep loss (in minutes), plus a penalty for each worker whose expected number of short nights exceeds a threshold (10 per cycle), plus a penalty per violated off request (60 minutes each).

**Why:** The first two parts follow the same definition as the evaluator (`evaluator/objective.py`), so a roster is planned and scored in the same way. The request penalty is only in the solver. In the sensitivity analysis, a threshold of 12.5 lowered sleep loss slightly but raised the number of workers above 10 expected short nights from 1 to 8, so the threshold stays at 10.

### Channeling between `shifts` and `assigned_team`

**Decision:** The team schedule from the 28-day cycle is fixed data: for each day, which team has early, late, night and off. The channeling constraint states that the shift of worker i on day d equals the shift that team `assigned_team[i, d]` has in that table on day d. In CPMpy this is an Element constraint: the constant table is indexed with the variable `assigned_team[i, d]`.

- No swap: `assigned_team[i, d] == home_team[i]`
- Swap: `assigned_team[i, d] != home_team[i]`. This inequality is itself the record of the swap.

**Why:** A swap can only be registered if it is fixed which team owns which shift on each day. Shifts are assigned to workers, and the team label follows from the shift, so `assigned_team` remains a variable and the freedom to give a worker a different shift is kept.

**Alternative set aside:** Only requiring that workers with the same `assigned_team` on a day work the same shift. This does not tie team labels to shifts, so the solver could choose the labels freely and swaps could not be identified.

**Off days:** A worker who is off stays in the home team, so being off does not count as a swap. The exception is a day with a day-off request: the worker may then be off while the home team works, and is placed in that day's off team. In the first result, no such request on a working day of the home team was granted. A likely reason: total demand equals total capacity, so every worker works exactly 21 shifts, and a day off has to be swapped for an extra shift on another day within the rest rules.
