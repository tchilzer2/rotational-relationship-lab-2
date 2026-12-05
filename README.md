# Rotational Relationship Lab, part 2: the Chilzer State Engine (Phases 5–6)

> **Continued in part 3:** Phase 7 (a whole-chip health check of quantum processors) and the software it became, the Chilzer QPU Doctor, are in
> [tchilzer2/rotational-relationship-lab-3](https://github.com/tchilzer2/rotational-relationship-lab-3), DOI [10.5281/zenodo.24847073](https://doi.org/10.5281/zenodo.24847073).

**Author:** Thomas Michael Chilzer Jr. **AI contributor:** Claude (Anthropic), see [CONTRIBUTIONS.md](CONTRIBUTIONS.md).
**DOI:** [10.5281/zenodo.24791734](https://doi.org/10.5281/zenodo.24791734) (all versions of part 2).

**Part 2 holds Phases 5 and 6.** Phases 1–4 are in **part 1**:
[rotational-relationship-lab](https://github.com/tchilzer2/rotational-relationship-lab), concept DOI
[10.5281/zenodo.24737534](https://doi.org/10.5281/zenodo.24737534). The lab is published in parts because Zenodo
allows at most 100 files per record, and every file is uploaded on its own so it can be read in the browser.
Web page: [chilzer.com/lab](https://chilzer.com/lab). Data on Hugging Face:
[LightSoldier7/rotational-relationship-lab-2](https://huggingface.co/datasets/LightSoldier7/rotational-relationship-lab-2).

## Abstract

Part 2 turns the lab's two-state nodes into the **Chilzer State Engine™ (CSE)** (named by Thomas): certified two-state
parts, coupled by the coupling law and written by direct addressing, that carry data through deterministic prime
cycles with exact relations between the data before the engine and after it, so that statistical outcomes can be
shaped in predictable ways. **Phase 5** builds the engine and feeds it a local LLM's token statistics, simulated
quantum outcomes and baselines, with Thomas's **Auxiliary Control** as a separately controlled noise source.
**Phase 6** takes the engine to quantum systems: Fermat planes fill 4-, 8- and 16-qubit registers exactly, a quantum
measurement returns the class number h(−3p), and the circuits ran on three real IBM quantum computers. Predictions were
committed before every run and every hardware job; failures and corrections are reported. No quantum advantage is
claimed.

## The phases, in order

### Phase 5 design (v1.0.0–v1.0.1)
[PHASE5_DRAFT.md](PHASE5_DRAFT.md): carrier and pinned roles in coupled constructs, the offset write law on the 96-plane
construct, and the Auxiliary Control (Thomas's idea). Script: `experiments/p5_write_law_explore.py`.

### Phase 5: the state engine (v1.1.0)
[RESULTS_PHASE5.md](RESULTS_PHASE5.md), predictions committed first in [PREDICTIONS_PHASE5.md](PREDICTIONS_PHASE5.md),
parts in [PARTS_CATALOG.md](PARTS_CATALOG.md). 11 of 17 predictions passed; each failure has its diagnosis.
* **E31, the parts:** 51 certified two-state parts with data sheets.
* **E32–E33, the engine laws:** checked on 2,000 seeded constructs. **Direct addressing** (E32f) gives each input bit
  its own part; the write matrix is the identity in 2,000 of 2,000 constructs.
* **E34, the inputs:** the local LLM's per-token entropy, top-1 probability and logit gap, simulated quantum
  outcomes, a random source and a counter. The Auxiliary Control never disturbed the written content.
* **E35, quantum check:** 14 amplitude-estimation circuits (13–23 qubits) match the engine within 3 × 10^−14 in
  simulation.
* **E36, before and after:** every output is predicted from the data sheets alone; mutual information and Hamming
  distances carry through unchanged; two output channels (state and time), by an exact additive law; 63 of 5,000
  constructs turn input level into output tick in order (shaping).

### Phase 6: the Chilzer State Engine meets quantum systems
[RESULTS_PHASE6.md](RESULTS_PHASE6.md), predictions committed first in [PREDICTIONS_PHASE6.md](PREDICTIONS_PHASE6.md).
21 of 25 scored predictions passed (10 of 11 in simulation, 11 of 14 on hardware).
* **Parts A–B, exact simulation (v1.2.0).**
  * E37: planes 17, 257 and 65537 fill 4-, 8- and 16-qubit registers, and **a measurement returns the class number**:
    P(k = m/2) = (2h/m)².
  * E38: writes act as **phase dials** on interference, by an exact convolution law. On the 17 × 257 Hit field one
    write lifts a frequency from 0.0005 to 0.10, a factor of 189.
  * E39: the Auxiliary Control is one X gate on the top qubit; Theorem 2 becomes a selection rule (every odd
    frequency of a Hit field has probability 0).
  * E40: CSE known-answer circuits calibrate readout noise. The committed ladder failed and exposed a new law (writes
    cannot change the low bits of a spectral readout); a mixed-family ladder corrected 24 of 24 held-out circuits.
  * E41: the CSE toolkit predicts every output from data sheets alone (2,000/2,000); no construct of the catalog gives
    3 ordered output bits.
* **Part C, real IBM hardware (v1.3.0; scoring corrected in v1.4.0).** E42: plane 17 on ibm_kingston and
  ibm_marrakesh. Both read the class number h(−51) = 2 and the Hit count 6. Rescored with readout correction by physical
  qubit, Part C passes 4 of 4 (first scored 3 of 4; that T2 diagnosis is withdrawn).
* **Parts D–E, more hardware and the analysis (v1.4.0).** E43 and E45 on ibm_marrakesh, ibm_fez and ibm_kingston;
  E44 across all runs. Found: the local-witness law (the selection-rule leak measures only the qubit the field never
  touches, which explains the 8-qubit D4a failure); engine checks that caught two qubit faults the listed calibration
  missed; write averaging cutting error 14–32%; a reproducible per-move error fingerprint. Sections 9–10 of
  RESULTS_PHASE6.md give the design rules and where the engine fits: verification, built-in error detection and
  variance reduction.

### v1.5.0 (2026-12-04): reorganized
Part 2 now holds Phases 5–6 only. The Phase 4 files that earlier versions carried (RESULTS/PREDICTIONS_PHASE4, E28b,
E30, and part 1's zip-only files) are in part 1, where they belong. Seven charts were added for Phase 5–6 results that
had none, drawn from the existing results files (no new runs), and the two console logs of the Part C job submissions
were restored.

### v1.5.1 (2026-12-04): wording
The E38 and E35 summaries state their figures exactly, and RESULTS_PHASE6.md names Claude as the source of the
Part C mapping error. A Hugging Face card was added (`hf_card.md`). No results changed.

## What is here

| | |
|---|---|
| `PHASE5_DRAFT.md` | Phase 5 design |
| `PREDICTIONS_PHASE5.md`, `RESULTS_PHASE5.md`, `PARTS_CATALOG.md` | Phase 5 |
| `PREDICTIONS_PHASE6.md`, `RESULTS_PHASE6.md` | Phase 6 (Parts A–E) |
| `charts/` | Phase 5 charts (`p5_*`) and Phase 6 charts (`p6_*`) |
| `experiments/` | p5_write_law_explore, E31–E36 (Phase 5), E37–E45 (Phase 6), and the two chart scripts |
| `results/` | Every record (JSON with script hash, versions, runtime), the LLM statistics, the hardware runs with job IDs and calibrations, run logs and QASM circuits |
| `lab/` | The engine code. `parts.py`, `engine.py`, `inputs.py` (Phase 5) and `qfields.py`, `cse.py` (Phase 6) are new here; `core.py`, `nodes.py`, `landscape.py`, `qcompile.py`, `discovery.py`, `record.py` are the shared base code from part 1, unchanged, kept so that part 2 runs on its own |
| `data/` | Inputs: the certified nodes from the node research (`node_certificates/`), and part 1's E30 inner nodes (`part1_E30_inner_nodes.json`), from which 38 of the 51 parts are built |
| `tests/` | Self-checks: `test_engine.py`, `test_qfields.py` (new here) and the shared `test_core.py`, `test_nodes.py` |

## Run

```
pip install numpy scipy matplotlib
python run_all.py          # add --llm to collect the LLM statistics again (needs Ollama)
# E42/E43 hardware runs need qiskit, qiskit-ibm-runtime and an IBM Quantum account; run_all only re-scores the saved
# runs (e44 --ibm adds circuit durations, which needs the account)
```

## Home

The home of this work is the **Chilzer Quantum Labs** at <https://quantum.chilzer.com>: every part of the lab, the Library of DOIs, the Chilzer QPU Doctor and the Board. Also: <https://chilzer.com> · Hugging Face <https://huggingface.co/LightSoldier7> · GitHub <https://github.com/tchilzer2>


## Trademarks

Chilzer Labs™, Chilzer Quantum Labs™ and the Chilzer Quantum Labs logo, Chilzer State Engine™, Chilzer QPU Doctor™ and the Chilzer QPU Doctor logo, Chilzer AI™, Chilzer Autonomous Mobile Intelligence™, CAMI³™, Context Attention Management Integrations™, Chilzer Cycles™, Rotational Relationship Lab™, Project White Hole™, LightSoldier7™ and the slogan Deciding Our Intent™ are trademarks of Thomas Michael Chilzer Jr. The licenses do not grant any right to use these names; see [TRADEMARKS.md](TRADEMARKS.md).
