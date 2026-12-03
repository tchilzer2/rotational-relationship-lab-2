# Rotational Relationship Lab, part 2: the Chilzer State Engine

**Author:** Thomas Michael Chilzer Jr. **AI contributor:** Claude (Anthropic), see [CONTRIBUTIONS.md](CONTRIBUTIONS.md).
**DOI:** [10.5281/zenodo.24791734](https://doi.org/10.5281/zenodo.24791734) (all versions; v1.4.0 is 10.5281/zenodo.24802007; v1.3.0 is 10.5281/zenodo.24801395; v1.2.0 is 10.5281/zenodo.24800387; v1.1.0, Phase 5, is 10.5281/zenodo.24794073)

This repository continues [**rotational-relationship-lab**](https://github.com/tchilzer2/rotational-relationship-lab)
(Phases 1–4; concept DOI [10.5281/zenodo.24737534](https://doi.org/10.5281/zenodo.24737534); Hugging Face
[LightSoldier7/rotational-relationship-lab](https://huggingface.co/datasets/LightSoldier7/rotational-relationship-lab);
page [chilzer.com/lab](https://chilzer.com/lab)). The node data come from the earlier node research,
*Full-reptend prime planes and two-state node constraints* ([10.5281/zenodo.24639104](https://doi.org/10.5281/zenodo.24639104)).

**Why a part 2.** Zenodo allows at most 100 files in a record. Every file here is uploaded loose, so it can be read
in the browser, not only inside a zip. Each part is filled to about 100 files, including its zips; then the work
continues in a new repository and a new record, linked to this one.

## What is here

| | |
|---|---|
| [RESULTS_PHASE6.md](RESULTS_PHASE6.md) | **Phase 6 results: the Chilzer State Engine meets quantum systems** (E37–E41) |
| [PREDICTIONS_PHASE6.md](PREDICTIONS_PHASE6.md) | Phase 6 predictions, committed before the runs |
| [RESULTS_PHASE5.md](RESULTS_PHASE5.md) | **Phase 5 results: the state engine** (E31–E36), every prediction scored |
| [PREDICTIONS_PHASE5.md](PREDICTIONS_PHASE5.md) | Phase 5 predictions, committed before the runs |
| [PARTS_CATALOG.md](PARTS_CATALOG.md) | The 51 parts and their data sheets |
| [PHASE5_DRAFT.md](PHASE5_DRAFT.md) | Phase 5 design |
| [RESULTS_PHASE4.md](RESULTS_PHASE4.md), [PREDICTIONS_PHASE4.md](PREDICTIONS_PHASE4.md) | Phase 4 write-up, including Part 3 (E30, section 5b), the last result of part 1 |
| `lab/` | The lab's code; Phase 5 adds `parts.py` (catalog, data sheets), `engine.py` (constructs, writes, Auxiliary Control) and `inputs.py` (LLM statistics, Gray quantizer); Phase 6 adds `qfields.py` (fields on a qubit register, QASM, noisy simulation) and `cse.py` (the CSE toolkit) |
| `experiments/` | E30, E31–E36 and the Phase 5 charts script |
| `results/` | Every record (JSON with script hash, versions, runtime), the LLM statistics, the run logs and QASM circuits |
| `charts/` | Phase 5 charts |
| `data/node_certificates/` | The certified nodes and coupled clocks |
| `from-part-1/` | Files that part 1's Zenodo records held only inside zips: the QASM circuits, the E4 run log, the web page source and the Hugging Face card |
| `tests/` | Self-checks |

## Where things stand

**The Chilzer State Engine (CSE)** (named by Thomas) is the state engine of this lab: certified two-state parts
coupled by the coupling law, written by direct addressing, read through two output channels (state and time), with
the Auxiliary Control choosing the read phase.

* **Phase 6: the CSE meets quantum systems (v1.2.0).** Exact simulations; no hardware.
  * Planes 17, 257 and 65537 have periods 2^4, 2^8 and 2^16, so one cycle fills a qubit register exactly. The
    Auxiliary Control is then one X gate on the top qubit.
  * **A quantum measurement returns the class number h(−3p):** P(k = m/2) = (2h/m)² for all three planes.
  * Theorem 2 becomes a selection rule: every odd frequency of a Hit field has probability exactly 0.
  * Writes act as **phase dials** on interference, by an exact convolution law. One write lifts a frequency's
    probability by a factor of 189.
  * CSE known-answer circuits calibrate readout noise. One committed prediction failed and exposed a new law: writes
    cannot change the low bits of a spectral readout.
  * **Parts C–E, on real IBM quantum computers (v1.3.0–v1.4.0).** Eight jobs on three Heron machines (ibm_kingston,
    ibm_marrakesh, ibm_fez).
    * All three read plane 17's class number h = 2 and its Hit count 6, and kept the Auxiliary Control and
      Theorem 2's Hadamard-test values.
    * **Found:**
      * the local-witness law: the selection-rule leak measures only the one qubit the field never touches;
      * engine checks that caught two qubit faults IBM's listed calibration missed;
      * write averaging cutting the error 14–32%;
      * a reproducible per-move error fingerprint.
    * **v1.4.0 corrects the v1.3.0 scoring of Part C.** Readout correction must follow the physical qubit; see
      RESULTS_PHASE6.md, section 6.
    * Sections 9–10 give the design rules and where the engine fits best in quantum systems: verification,
      built-in error detection, and variance reduction.
  * 21 of 25 scored predictions passed (10 of 11 in simulation, 11 of 14 on hardware).
* **Phase 5: the state engine (v1.1.0).** Built from 51 certified parts. It takes in the local LLM's per-token
  entropy, top-1 probability and logit gap, simulated quantum measurement outcomes, and baselines. Thomas's goal for
  it: relationships between the data before the engine and after, so that the outcomes of statistical inputs can be
  shaped in predictable ways. Main results:
  * **Direct addressing:** every input bit has its own part, and the write matrix is the identity in 2,000 of 2,000
    constructs.
  * **Before and after are exactly related.** Every output is predicted from the data sheets alone. Mutual
    information and Hamming distances between inputs carry through unchanged.
  * **Two output channels:** the state channel carries every bit. The time channel (where the lock's tick sits)
    carries the bits of parts whose period does not divide the others', by an exact additive law.
  * 63 of 5,000 random constructs turn input level into output tick **in order**: a predictable shaping map.
  * The **Auxiliary Control** never disturbs the written content.
  * Amplitude-estimation circuits match the engine's exact prediction.
  * Six of the 17 committed predictions failed. Each is reported with its diagnosis in RESULTS_PHASE5.md.
* **E30 (Phase 4 Part 3).** An uncapped search of all 145,498 sub-rosters of up to 6 planes (plane 7 excluded) of
  the 33-plane core clock. 4 of 4 predictions passed. It found 94 six-plane inner nodes, 47 of them new minimal ones.

## Run

```
pip install numpy scipy matplotlib
python run_all.py          # add --llm to collect the LLM statistics again (needs Ollama)
# E42/E43 hardware runs need qiskit, qiskit-ibm-runtime and an IBM Quantum account; run_all only re-scores the saved
# runs (e44 --ibm adds circuit durations, which needs the account)
```
