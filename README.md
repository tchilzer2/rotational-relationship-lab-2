# Rotational Relationship Lab, part 2: the state engine

**Author:** Thomas Michael Chilzer Jr. **AI contributor:** Claude (Anthropic), see [CONTRIBUTIONS.md](CONTRIBUTIONS.md).
**DOI:** [10.5281/zenodo.24791734](https://doi.org/10.5281/zenodo.24791734) (all versions; v1.1.0, Phase 5, is 10.5281/zenodo.24794073)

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
| [RESULTS_PHASE5.md](RESULTS_PHASE5.md) | **Phase 5 results: the state engine** (E31–E36), every prediction scored |
| [PREDICTIONS_PHASE5.md](PREDICTIONS_PHASE5.md) | Phase 5 predictions, committed before the runs |
| [PARTS_CATALOG.md](PARTS_CATALOG.md) | The 51 parts and their data sheets |
| [PHASE5_DRAFT.md](PHASE5_DRAFT.md) | Phase 5 design |
| [RESULTS_PHASE4.md](RESULTS_PHASE4.md), [PREDICTIONS_PHASE4.md](PREDICTIONS_PHASE4.md) | Phase 4 write-up, including Part 3 (E30, section 5b), the last result of part 1 |
| `lab/` | The lab's code; Phase 5 adds `parts.py` (catalog, data sheets), `engine.py` (constructs, writes, Auxiliary Control) and `inputs.py` (LLM statistics, Gray quantizer) |
| `experiments/` | E30, E31–E36 and the Phase 5 charts script |
| `results/` | Every record (JSON with script hash, versions, runtime), the LLM statistics, the run logs and QASM circuits |
| `charts/` | Phase 5 charts |
| `data/node_certificates/` | The certified nodes and coupled clocks |
| `from-part-1/` | Files that part 1's Zenodo records held only inside zips: the QASM circuits, the E4 run log, the web page source and the Hugging Face card |
| `tests/` | Self-checks |

## Where things stand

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
```
