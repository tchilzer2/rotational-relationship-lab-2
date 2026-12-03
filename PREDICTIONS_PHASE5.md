# Phase 5 predictions: the state engine

Written 2026-12-03 and committed **before any Phase 5 experiment runs**. Failed predictions will be reported as
failures in RESULTS_PHASE5.md. Design: [PHASE5_DRAFT.md](PHASE5_DRAFT.md). The state-engine goal, the choice of all three
LLM statistics, and the **Auxiliary Control** (the free bit as a separately controlled noise source) are Thomas's.
Theorem 2, on which the carrier/pinned roles rest, is Thomas's (DOI 10.5281/zenodo.24639104).

## Definitions

* **Part:** a certified two-state roster (a node, a small node, or an inner node at its clock dials), with period T
  and ticks a, a + T/2.
* **Construct:** parts P_0 … P_{n−1}. Part 0 sits at offset 0, and part i couples to the construct built so far at
  one of its two working offsets (coupling law, Phase 4): k_i when write bit s_i = 0, k_i + g_i/2 when s_i = 1, where
  g_i = gcd(T_i, L_{<i}). L = lcm of all T_i. The construct's two states are X and X + L/2.
* **Carrier:** a part whose state differs between X and X + L/2. **Pinned:** a part whose state is the same at both.
* **Write shift** of part i: h_i = g_i/2.
* **Auxiliary Control:** a control bit per step that chooses the read phase (tick X or X + L/2).
* **delta(p)** = Hits at even ticks minus Hits at odd ticks of plane p at dial 0 = −(3/p) h(−3p) for p ≡ 1 (mod 4),
  and 0 for p ≡ 3 (mod 4) (E18).

## Derivations behind E32c and E33a (written before the runs)

**E32c (write matrix).** Changing write bit s_i moves part i to its other working offset with respect to the rest
R_i of the construct. The rest's two states are unchanged as a set, so the new construct pairs part i's states with
R_i's states the other way round. Read at a fixed construct state, this flips part i relative to R_i, or equivalently
flips the parts of R_i on R_i's own top 2-adic level relative to part i. Consequences:
(1) a write on a pinned part flips that part only;
(2) a write on the unique carrier c flips exactly the pinned parts j with v2(T_j) = v2(lcm of the others), the
second-highest level;
(3) a write on one of several tied carriers flips the XOR relation between it and the other tied carriers.

**E33a (class-number readout under writes).** A write adds h_i to every dial of part i. A part's even-minus-odd Hit
readout over L changes sign exactly when the added shift is odd. Every write shift found so far is even (the 9 nodes
of the 96-plane construct: v2(h) from 1 to 8), because g_i is a gcd of two periods divisible by 4. So no write
changes the even-minus-odd class-number readout.

## Part 1: parts, engine laws, readouts (E31–E33)

| ID | Prediction | Fails if |
|----|------------|----------|
| E31 | Every part in the catalog reproduces exactly: the 9 certified nodes against their certificates, and the small and inner nodes against E28b/E30 and the earlier records. Every part has N = 2, ticks T/2 apart, and flip set = planes with v2(m) = v2(T) (Theorem 2). | Any mismatch. |
| E32a | Carrier law: in every construct tested (seeded random constructs of 2–5 catalog parts, at least 2,000, every write pattern), exactly the parts with v2(T_i) = v2(L) are carriers. | Any other carrier or pinned set. |
| E32b | Write law: every write pattern gives N = 2. The pinned pattern is a GF(2)-linear function of the write bits whose rank equals the number of pinned parts plus (number of tied carriers − 1). Every pinned pattern is reachable. | Any N ≠ 2, nonlinearity, or rank deficit. |
| E32c | Write matrix, rules (1)–(3) above, in every construct tested. | Any entry differing. |
| E32d | Tied carriers switch together, and writes reach both values of every XOR relation among them. | Otherwise. |
| E32e | Readout: the class words at X and X + L/2 differ exactly on the flip sets of the carriers (planes with v2(m) = v2(L)), and every pinned part's class word is the same at both. | Any other difference. |
| E33a | The construct's even-minus-odd Hit readout, Σ over planes of (L/m)·(±delta(p)), is identical for every write pattern of every construct tested. | Any write changes it. |
| E33b | Every write shift h is even. A write changes a plane's Hit profile over ticks mod 2^j only at levels j > v2(h). At level j = v2(h) + 1, the new profile is the old one rotated by half a turn. So written input is recorded on the 2-adic levels above each write's v2(h). | Any profile change at a level j ≤ v2(h), or a level v2(h)+1 change that is not the half rotation. |
| E33c | Open, no prediction: are the Hit profiles of single planes over ticks mod 4 and mod 8 (at dial 0) related to class numbers, the way E18 relates mod 2 to h(−3p)? The discovery ledger tests candidate relations on a training half of primes and checks them on a held-out half. | (Exploratory.) |

## Part 2: inputs, Auxiliary Control, quantum, usefulness (E34–E36)

Inputs:
* **LLM:** the local model qwen3-vl 8B (Ollama, greedy, top-k log-probabilities). For 140 prompts (120 with known
  short answers, 20 open), per token: top-k entropy, top-1 probability, logit gap (top-1 minus top-2
  log-probability).
* **Quantum:** exact simulations (no hardware). Amplitude-estimation readouts of small parts and constructs (period ≤
  512), compiled to OpenQASM 2.0 and run on the lab's statevector simulator, plus seeded measurement samples.
* **Baselines:** a seeded uniform RNG and a deterministic counter.

Each stream is quantized into the construct's write bits by Gray code, with bins fitted on a calibration half and
used on a held-out half.

| ID | Prediction | Fails if |
|----|------------|----------|
| E34a | Auxiliary Control isolation: for every input source, the pinned readout stream is bit-for-bit identical with the control running (random read phases) and without it. Only the carrier bits follow the control. | Any pinned bit changes. |
| E34b | Lossless encoding: every engine output decodes back to its quantized input value (100%), so MI(output; quantized statistic) = H(quantized statistic). Entropy, top-1 probability and logit gap give different output streams (no two identical on the held-out half), and their pairwise mutual information is reported. | A decoding failure, or two statistics with identical streams. |
| E34c | Open, no prediction: which engine readouts separate the input sources (LLM statistics, quantum samples, RNG, counter) on held-out data, and how well. | (Exploratory.) |
| E35a | For every small part and construct compiled to QASM, the simulated amplitude-estimation output distribution matches canonical_distribution(a, M), with a = (marked ticks)/2^n computed exactly by the engine, to total variation < 1e−9. Changing a write changes the marked set, and the simulated distribution follows the new prediction to the same accuracy. | Any total variation ≥ 1e−9. |
| E35b | Quantum loop: 10,000 seeded measurement samples per circuit, fed into the engine as input, give an output histogram consistent with the exact Born distribution pushed through the engine (chi-square test, p > 0.001 for every circuit). | Any p ≤ 0.001. |
| E36 | Usefulness for statistical construct results: on the 120 known-answer prompts, answer correctness is predicted (logistic regression, 5-fold cross-validation, folds by prompt) from (a) raw LLM statistics, (b) engine outputs alone, (c) both. **Prediction: (b) does not beat (a)** (AUC of (b) ≤ AUC of (a) + 0.02). The engine is a deterministic, lossless transform of the quantized statistics, so it cannot add information; a gain could only come from making the information easier for a simple classifier to use. | AUC(b) > AUC(a) + 0.02. |
