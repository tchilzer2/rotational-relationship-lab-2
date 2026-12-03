# Rotational Relationship Lab, part 2: toward a directed state engine

**Author:** Thomas Michael Chilzer Jr. **AI contributor:** Claude (Anthropic), see [CONTRIBUTIONS.md](CONTRIBUTIONS.md).
**DOI:** [10.5281/zenodo.24791734](https://doi.org/10.5281/zenodo.24791734) (all versions; v1.0.0 is 10.5281/zenodo.24791735)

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
| [PHASE5_DRAFT.md](PHASE5_DRAFT.md) | Phase 5 design, in progress: a directed state engine built from coupled nodes |
| [RESULTS_PHASE4.md](RESULTS_PHASE4.md), [PREDICTIONS_PHASE4.md](PREDICTIONS_PHASE4.md) | Phase 4 write-up, including Part 3 (E30, section 5b), the last result of part 1 |
| `lab/` | The lab's code (planes, exact CRT, landscapes, nodes, QASM compiler, discovery ledger, records) |
| `experiments/e30_inner_without_7_full.py` | E30: complete search for inner nodes to 6 planes |
| `experiments/p5_write_law_explore.py` | Reproduces the Phase 5 draft's carrier/pinned and write-law numbers |
| `results/` | E30 record and run log; E28b record (E30 checks its counts) |
| `data/node_certificates/` | The certified nodes and coupled clocks |
| `from-part-1/` | Files that part 1's Zenodo records held only inside zips: the QASM circuits, the E4 run log, the web page source and the Hugging Face card |
| `tests/` | Self-checks |

## Where things stand

* **E30 (Phase 4 Part 3).** An uncapped search of all 145,498 sub-rosters of up to 6 planes (plane 7 excluded) of
  the 33-plane core clock. 4 of 4 predictions passed. It found 94 six-plane inner nodes, 47 of them new minimal ones,
  all mixing nodes, with periods from 1,296 to 20,736. Plane 17 sits in two nodes; its two copies have identical
  Hits and opposite class signs.
* **Phase 5 (design).** In every coupled construct, the node with the highest power of 2 in its period carries the one
  free bit, and the other nodes are pinned. Choosing between each coupling's two working offsets writes the pinned
  values. On the 96-plane construct, all 512 write combinations keep the lock at exactly two states and reach all 256
  pinned patterns, combining by XOR. The free bit becomes the **Auxiliary Control** (Thomas's idea): a separately
  controlled noise source beside the LLM statistics tested as input noise (token probabilities, entropy, logit gaps).
  Predictions will be committed before any Phase 5 run.

## Run

```
pip install numpy
python run_all.py
```
