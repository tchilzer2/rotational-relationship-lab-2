---
license: cc-by-4.0
pretty_name: Rotational Relationship Lab, part 2 (Phases 5-6)
tags:
- number-theory
- mathematics
- quantum-computing
- full-reptend-primes
- reproducibility
size_categories:
- n<1K
---

# Rotational Relationship Lab, part 2: results of Phases 5–6 (the Chilzer State Engine)

> **Continued in part 3:** Phase 7 (a whole-chip health check of quantum processors) and the software it became, the Chilzer QPU Doctor, are in
> [tchilzer2/rotational-relationship-lab-3](https://github.com/tchilzer2/rotational-relationship-lab-3), DOI [10.5281/zenodo.24847073](https://doi.org/10.5281/zenodo.24847073).

DOI: [10.5281/zenodo.24791734](https://doi.org/10.5281/zenodo.24791734) · Code:
[tchilzer2/rotational-relationship-lab-2](https://github.com/tchilzer2/rotational-relationship-lab-2) · Page:
[chilzer.com/lab](https://chilzer.com/lab)

**Part 2 holds Phases 5 and 6.** Phases 1–4 are in part 1: data
[LightSoldier7/rotational-relationship-lab](https://huggingface.co/datasets/LightSoldier7/rotational-relationship-lab),
DOI [10.5281/zenodo.24737534](https://doi.org/10.5281/zenodo.24737534).

Each `results/E*.json` holds the script name and SHA-256 hash, the Python and NumPy versions, the parameters, the
verdict for each prediction (committed in `PREDICTIONS_PHASE5.md` / `PREDICTIONS_PHASE6.md` before the runs) and the
raw numbers. The hardware records keep the IBM job IDs, raw counts and run-time calibrations. To reproduce, clone the
GitHub repository and run `python run_all.py`.

## Phase 5: the state engine (`RESULTS_PHASE5.md`; 11 of 17 predictions passed, each failure diagnosed)
* E31: 51 certified two-state parts with data sheets (`PARTS_CATALOG.md`).
* E32–E33: engine laws on 2,000 seeded constructs; with direct addressing (E32f) the write matrix is the identity in
  2,000 of 2,000.
* E34: inputs are a local LLM's per-token entropy, top-1 probability and logit gap (qwen3-vl 8B, 140 prompts),
  simulated quantum outcomes, a random source and a counter; the Auxiliary Control (Thomas's idea) never disturbed the
  written content.
* E35: 14 amplitude-estimation circuits (13–23 qubits) match the engine within 3 × 10^−14 in simulation.
* E36: every output is predicted from the data sheets alone; mutual information and Hamming distances carry through
  unchanged; two output channels (state and time); 63 of 5,000 constructs shape input level into output tick in order.

## Phase 6: the Chilzer State Engine meets quantum systems (`RESULTS_PHASE6.md`; 21 of 25 passed)
* Parts A–B, exact simulation: planes 17, 257 and 65537 fill 4-, 8- and 16-qubit registers, and a measurement
  returns the class number h(−3p) (h = 2, 6, 138); writes are phase dials (on the 17 × 257 Hit field one write lifts a
  frequency by a factor of 189); Theorem 2 becomes a selection rule; CSE known-answer circuits calibrate readout noise
  (24 of 24 held-out circuits corrected).
* Part C, real IBM hardware: ibm_kingston and ibm_marrakesh read plane 17's class number h(−51) = 2 and its Hit count 6
  (4 of 4, after the v1.4.0 correction of the readout mapping).
* Parts D–E: more jobs on ibm_marrakesh, ibm_fez and ibm_kingston, and the analysis: the local-witness law, engine
  checks that caught two qubit faults, write averaging cutting error 14–32%, a reproducible per-move fingerprint. The
  8-qubit plane-257 readout failed (D4a) and the write-up explains why. No quantum advantage is claimed.

Author: Thomas Michael Chilzer Jr. AI contributor: Claude (Anthropic, Claude Opus 5.5), who wrote the code,
predictions, analysis, hardware circuits and documents. See `CONTRIBUTIONS.md`.

## Home

The home of this work is the **Chilzer Quantum Labs™** at <https://quantum.chilzer.com>: every part of the lab, the Library of DOIs, the Chilzer QPU Doctor and the Board. Also: <https://chilzer.com> · GitHub <https://github.com/tchilzer2> · Hugging Face <https://huggingface.co/LightSoldier7>

## Trademarks

Chilzer Labs™, Chilzer Quantum Labs™ and the Chilzer Quantum Labs logo, Chilzer State Engine™, Chilzer QPU Doctor™ and the Chilzer QPU Doctor logo, Chilzer AI™, Chilzer Autonomous Mobile Intelligence™, CAMI³™, Context Attention Management Integrations™, Chilzer Cycles™, Rotational Relationship Lab™, Project White Hole™, LightSoldier7™ and the slogan Deciding Our Intent™ are trademarks of Thomas Michael Chilzer Jr. The licenses do not grant any right to use these names; see [TRADEMARKS.md](https://github.com/tchilzer2/rotational-relationship-lab-3/blob/main/TRADEMARKS.md).
