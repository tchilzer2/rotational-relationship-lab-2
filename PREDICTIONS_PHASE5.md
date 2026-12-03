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
| ~~E36 (withdrawn)~~ | *Withdrawn before it ran, at Thomas's direction (2026-12-03): predicting whether the LLM's answer is right is not a goal of the engine. Replaced by E36a–f below.* | — |

## Part 2b (written 2026-12-03, after E34 and E35 started and before E36 runs): before-and-after relationships

Thomas's goal for the engine: find the relationships between the data **before** it goes through the engine and
**after**, so that the outcomes of statistical inputs can be shaped in predictable ways. The tests below use the
engine's **direct addressing** (found in E32f, exploratory: every part except the first carrier is written by moving
its own offset by h_i = gcd(T_i, lcm of the others)/2), with sequential mode reported alongside. The inputs are the
held-out tokens of the three LLM statistics, the quantum samples, the RNG and the counter, as in E34, through C5
(4 bits) and C96 (8 bits).

**Derivation (affine tick law).** Write bit s_i moves part i's offset by h_i. The construct's tick X(w) then has to
satisfy t' = t - h_i (mod T_i/2) and t' = t (mod T_j/2) for every j != i. These congruences are compatible (h_i is a
multiple of gcd(T_i, T_j)/2), so they fix the displacement Delta_i modulo lcm of the T_j/2, which is L/2.
Displacements of several bits add, because sums of 0 and T_j/2 stay in {0, T_j/2} mod T_j. So
X(w) = X(0) + sum_i s_i Delta_i (mod L/2), with every Delta_i computable from the data sheets by the CRT alone.

| ID | Prediction | Fails if |
|----|------------|----------|
| E36a | Transfer law: in direct mode, every output pattern equals the Gray code of the input's quantized level, in the fixed order of the written parts, for every held-out value of every source, on C5 and C96. | Any mismatch. |
| E36b | Affine tick law: for every write pattern of C5 and C96 (and of 200 seeded random constructs of 2–5 parts), X(w) = X(0) + sum s_i Delta_i (mod L/2), and every Delta_i equals the data-sheet CRT formula above. | Any write pattern or Delta_i differing. |
| E36c | Prediction from the data sheets alone: for every held-out input of every source, the output tick (mod L/2) and the full class word of all planes are predicted exactly from X(0), the Delta_i formula and the parts' certified class words, without building the construct. | Any disagreement with the engine. |
| E36d | Relations carried through: for every pair of input statistics, MI(quantized inputs) = MI(engine outputs) exactly, and the Hamming distance between the outputs of any two inputs equals the Hamming distance between their Gray codes. | Any inequality. |
| E36e | The Auxiliary Control is a separate dimension: the tick read equals X(w) + c L/2 for control bit c, and both the input (from the tick mod L/2) and the control (from which half the tick lies in) are recovered exactly from the tick alone. | Any failure to recover either. |
| E36f | Open, no prediction (toward shaping): (1) how the output tick, as a number, relates to the input value (rank correlation, monotonicity) under Gray coding and under plain binary coding; (2) whether choosing and ordering parts can make the output tick an increasing function of the input level, which would make the engine a predictable, reorderable shaping map. | (Exploratory.) |
