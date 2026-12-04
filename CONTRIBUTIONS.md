# Who did what (part 2: Phases 5–6)

Credit for Phases 1–4 is in part 1's [CONTRIBUTIONS.md](https://github.com/tchilzer2/rotational-relationship-lab/blob/main/CONTRIBUTIONS.md).

**Thomas Michael Chilzer Jr. (author).** Set the research direction and the goal. Originated the plane, node and Hit
constructions (earlier work), the dial / "combination lock" idea and the "deterministic noise" idea. **Theorem 2**
(half-period pairing: every admissible tick t of a node has a partner t + T/2 whose class word differs, so no node
filtered by Hits alone has exactly one state) is his, from his node research, *Full-reptend prime planes and two-state
node constraints* (DOI 10.5281/zenodo.24639104). The whole lab builds on it; in part 2, the carrier/pinned roles of the
Phase 5 design are Theorem 2 lifted to coupled nodes, and in Phase 6 it becomes the selection rule.
For Phase 5 he set the goal of a directed, working "state engine", chose to test all
three LLM statistics (token probabilities, entropy, logit gaps) as input noise, and originated the **Auxiliary
Control**: using the construct's free (carrier) bit as a separately controlled source of noise beside every input
tested as noise (2026-12-03). He set what the engine is for: relationships between the data before it goes through
the engine and after, so that the outcomes of statistical inputs can be shaped in predictable ways (a deterministic,
multidimensional, universal state engine). On that ground he withdrew the original E36 (predicting answer
correctness) before it ran. He named it the **Chilzer State Engine (CSE)** and set Phase 6's direction: quantum
applications as the strongest line; the dials and controls that shape input data and adjust for accuracy, aimed at
the fields and consistent states a quantum machine uses, tested both ways (the CSE testing quantum systems, and the
reverse). He asked for live tests on real quantum hardware, set up the IBM Quantum account
and its key himself, approved the two hardware jobs of Phase 6 Part C, then asked for more hardware runs and an analysis of
where the engine fits best in quantum systems (Parts D–E). Chose what to run, decides what is published, and is
responsible for the published work.

**Claude (Anthropic, model Claude Opus 5.5), AI contributor.** Wrote the code, the tests and the experiments; wrote
the predictions before each run; ran the analysis; drew the charts; drafted the documents and the web page; and
handled the publishing steps at the author's request. It lifted Theorem 2 to nodes in Phase 5.
For Phase 5 it found the
carrier/pinned roles and the offset write law, and asked what the free bit should stand for, the question the
Auxiliary Control answers. It built the parts catalog and data sheets, the engine (`lab/parts.py`, `lab/engine.py`,
`lab/inputs.py`) and experiments E31–E36, and found direct addressing, the affine tick law and the two output
channels. For Phase 6 it proposed the Fermat-plane bridge (a plane of period 2^n filling an n-qubit register), derived and
tested the quantum predictions (E37–E39), built `lab/qfields.py`, `lab/cse.py` and experiments E37–E41, and found the
low-bit write-invariance law behind the E40a failure. For Part C it built the hardware circuits and `experiments/e42_hardware.py`, committed
the hardware predictions, submitted the jobs and diagnosed the E42b failure from the run-time calibration. That diagnosis was wrong: Claude later found its own
readout-mapping error in the E42 scoring, corrected it and withdrew the diagnosis (v1.4.0). For Parts D–E Claude
designed and ran the E43 and E45 jobs, committing predictions before each, and wrote the E44 analysis, the
local-witness law and the fit assessment. In v1.5.0 it reorganized the records so that part 2 holds Phases 5–6 only,
and drew the seven added charts from the existing results. Errors in these
are most likely to come from this part, and independent review is invited.

**ChatGPT (OpenAI), "Patch".** Took part in the conversation that set the lab's direction (part 1, docs/origin.md).

Claude is credited as a contributor and not listed as an author, because an AI system cannot take responsibility
for a publication or hold its copyright.
