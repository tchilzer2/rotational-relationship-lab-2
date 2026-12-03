---
license: cc-by-4.0
pretty_name: Rotational Relationship Lab
tags:
- number-theory
- mathematics
- full-reptend-primes
- reproducibility
size_categories:
- n<1K
---

# Rotational Relationship Lab: results

DOI: [10.5281/zenodo.24737534](https://doi.org/10.5281/zenodo.24737534)

Machine-readable results and charts from the
[Rotational Relationship Lab](https://github.com/tchilzer2/rotational-relationship-lab). The lab maps relationships
between deterministic cycles: reciprocal orbits r(t) = b^(t+dial) mod p of primes ("planes"), with Hits defined as
3 | p + r, as in the earlier work
[full-reptend-node-constraints](https://github.com/tchilzer2/full-reptend-node-constraints)
(DOI 10.5281/zenodo.24639104).

Each `results/E*.json` holds the script name and SHA-256 hash, the Python and NumPy versions, the parameters, the
PASS/FAIL verdict for each prediction in `PREDICTIONS.md`, and the raw numbers. To reproduce, clone the GitHub
repository and run `python run_all.py`.

Headline findings (details, proofs and limits in `RESULTS.md`):

1. With dials (offsets), 3 planes can form a two-state lock, e.g. (17, 19, 97) at dials (0, 0, 12). At zero dials the
   smallest found is 4 planes. (Corrected in Phase 3: apart from the pair (7, 19), no pair below 10^6 is two-state at any dial.)
2. The independence estimate T·∏(h/m) is exactly the average of the joint count over all dial settings.
3. Only the Hit modulus 3 makes Hit sets invariant under the half-turn. Theorem 2 extends to any base, any even
   period, any dials and either direction.
4. A deterministic digit-noise probe between two planes is exactly zero at every lag when their periods have
   different 2-adic valuations.
5. Same prime with different bases = one wheel at a different gear ratio.
6. 1024-bit planes: direct addressing in well under a millisecond, and the synchronized lock is solved exactly by CRT.
7. Quantum stage is simulation only; no advantage is claimed.

Phase 2 (2026-12-02), experiments A to D, is in `RESULTS_PHASE2.md` with records E9 to E12: the digit-noise probe measures
class numbers; landscapes are flat exactly when half-periods are coprime (below 2,000); arbitrary dials on 1024-bit planes.

Phase 3 (2026-12-02) is in `RESULTS_PHASE3.md` with records E13 to E23:
* the private-prime reduction;
* the resonance law (flat ⇔ coprime half-periods for all pairs below 10^6);
* even/odd Hit balance = −(3/p)·h(−3p), held-out tested, which makes the 1024-bit landscape exact;
* complete compiled quantum programs, with the honest comparison: estimation beats sampling, not the algebra;
* discovery engine v0, with ledger `results/E23_ledger.jsonl`;
* two corrections to Phase 1.

Phase 4 (2026-12-03) is in `RESULTS_PHASE4.md` with records E24 to E30 (23 of 23 predictions passed; E30, the complete inner-node search to 6 planes, added in v1.3.1):
* the coupling law: two-state nodes coupled at any offset give 0 or 2 states, with two working offsets given by a
  formula, so nodes of nodes are always two-state or empty (a 96-plane two-state construct is built this way);
* noise through a node reads out a weighted sum of the class numbers h(−3p) of its planes;
* nodes match independent planes except in the last few "hands" of the lock;
* staggers and inner nodes: two-state nodes made of planes from different nodes inside a coupled clock, and a nesting law.

Author: Thomas Michael Chilzer Jr. AI contributor: Claude (Anthropic, Claude Opus 5.5), who wrote the code,
predictions, proofs, analysis and documents. See `CONTRIBUTIONS.md` in the GitHub repository.
