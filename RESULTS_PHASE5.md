# Phase 5 results: the state engine

Predictions: [PREDICTIONS_PHASE5.md](PREDICTIONS_PHASE5.md), committed before the runs:
* Parts 1–2: commit `8a7d1bc`.
* Part 2b: commit `c824ae0`. The original E36 was withdrawn before it ran, at Thomas's direction, and replaced by E36a–f.

Design: [PHASE5_DRAFT.md](PHASE5_DRAFT.md). Parts catalog: [PARTS_CATALOG.md](PARTS_CATALOG.md).
Modules: `lab/parts.py`, `lab/engine.py`, `lab/inputs.py`. Records: `results/E31_parts.json` …
`results/E36_before_after.json`. Self-checks: `tests/test_engine.py`.

Credits:
* **Thomas:** the goal (a deterministic, multidimensional, universal state engine that lets the outcomes of
  statistical inputs be shaped in predictable ways); the choice of all three LLM statistics; the **Auxiliary
  Control**; and Theorem 2, on which every role in the engine rests (DOI 10.5281/zenodo.24639104).
* **Claude:** built the parts catalog, the engine and the experiments.

**Score: 11 of 17 scored predictions passed.** Six failed, each with an exact diagnosis below:
* E32b and E32c: wrong for the build order committed.
* E33a and E33b: one part, the (7,19) pair, breaks them.
* E36a: off by a fixed constant.
* E36e: the time channel, a new finding.

Four exploratory studies were run without predictions: E32f, E33c, E34c and E36f. Two findings came out of the
failures: **direct addressing** and the **two output channels**. They are the main engineering results of this phase.

## The engine in one paragraph

* **Parts.** A part is a certified two-state roster (a node, a small node, or an inner node). There are 51 of them.
* **Constructs.** A construct couples parts at working offsets, by formula, with no search. Its lock always closes on
  exactly two ticks, X and X + L/2.
* **Roles.** The parts on the highest power-of-2 level are **carriers** and switch between the two ticks. Every other
  part is **pinned**.
* **Input.** Input values are quantized, Gray-coded and **written** by moving parts to their other working offset.
* **Reading.** The written content sits in the pinned states. The Auxiliary Control picks which of the two ticks is
  read.

## 1. Parts and data sheets (E31) — PASS

All 51 parts were rebuilt with the exact CRT and checked:
* the 9 certified nodes (7-, 11- and 14-plane);
* the (7,19) pair at dials (0, 1);
* the (17,19,97) triple at dials (0, 0, 12);
* the 4-plane node (17, 19, 97, 193);
* 39 inner nodes: (7, 97, 17), the 6 five-plane and the 32 minimal six-plane prime sets of E30.

The checks:
* the 9 certified nodes match their certificates tick for tick and class word for class word;
* 47 parts with T ≤ 10^7 also match brute force tick by tick;
* every part has exactly 2 ticks, T/2 apart, with flip set = planes with v2(m) = v2(T) (Theorem 2).

The data sheets give, for every part and every pair of parts: planes and dials, T, v2, ticks, class words, flip set,
the class-number (parity) readout, and the coupling data (g, the two working offsets, the write shift).

![the 51 parts: planes per part against period](charts/p5_parts.png)

## 2. Engine laws (E32, E33a–b; 2,000 seeded constructs of 2–5 parts, every write pattern)

| ID | Prediction | Result |
|---|---|---|
| E32a | Carriers = parts with v2(T_i) = v2(L) | **PASS**, 2,000/2,000. Every write pattern of every construct also kept exactly 2 states. |
| E32b | Writes linear over GF(2), full rank, every pattern reachable | **FAIL**. Rank right and every pattern reached in 2,000/2,000. Linear in 1,950/2,000. |
| E32c | Write-matrix rules (1)–(3) | **FAIL**, 1,137/2,000 in the committed sequential build. **2,000/2,000** when each write moves only its own part. |
| E32d | Tied carriers switch together; writes reach both values of every XOR relation | **PASS**, 461/461. |
| E32e | Class words at X and X + L/2 differ exactly on planes with v2(m) = v2(L) | **PASS**, 2,000/2,000. |
| E33a | The class-number (parity) readout is the same for every write | **FAIL**, 1,970/2,000. |
| E33b | Every write shift is even; profiles change only above the shift's 2-adic level | **FAIL** on the first clause (1,871/2,000 constructs with all shifts even). The profile rule held 2,000/2,000. |

**Why the failures happened.**
* **Sequential build.** The committed definition builds constructs in sequence: each part lines up with the construct
  built before it. A write on one part therefore also re-aligns every later part. The derivation behind E32b–c
  assumed a write moves its own part only.
* **The (7,19) pair.** It is the only part with v2(T) = 1 (T = 18). Every odd shift, and every parity-readout change,
  came from a construct that contains it: 30 of 30 in sequential mode, 5 of 5 in absolute mode, and none without it.

### Direct addressing (E32f, exploratory; new)

The derivation for E32c suggested a different way to write:
* every part **except the first carrier** is written;
* each write moves **only its own part**, by h_i = gcd(T_i, lcm of the other periods)/2.

On the same 2,000 constructs, this gives:
* exactly 2 states for every write pattern: **2,000/2,000**;
* a write map that is linear and one-to-one: **2,000/2,000**;
* a **write matrix that is the identity: 2,000/2,000**. Each written bit appears as exactly one part's state, and
  touches nothing else;
* a **class-number readout that never changes: 0 of 2,000**.

The last point follows from the catalog. A direct write can be odd only for the (7,19) pair. Both its primes are
≡ 3 (mod 4), so its class-number term delta is zero.

**Direct addressing is the engine's recommended implementation.** It turns any set of parts into a register in
which every input bit has its own place.

![engine laws: share of constructs where each held](charts/p5_engine_laws.png)

## 3. Fine profiles and class numbers (E33c, exploratory)

The question comes from the recovered direction: noise through in-step planes pulls out deep properties of the
primes. E18 showed that a plane's even-minus-odd Hit count is −(3/p)·h(−3p). Do finer profiles, Hits by tick mod 4
and mod 8, carry class numbers too?

Setup:
* 1,155 full-reptend primes p ≡ 1 (mod 4) below 60,000;
* the Phase 3 relation finder, run on a training half and checked on a held-out half;
* a library of h(−4p), h(−3p), h(−8p), h(−24p), 1 and p, plus their products.

Results:
* **Control:** it rediscovered E18 exactly, held out, in all four classes of p mod 24.
* **p ≡ 5 (mod 8): the mod-4 differences are exactly zero** (c0 = c2 and c1 = c3), held out. This follows from the
  half-turn. When v2(p − 1) = 2, half the period is 2 (mod 4), so the half-turn swaps the residues 0 ↔ 2 and 1 ↔ 3,
  and it keeps Hits.
* **p ≡ 1 (mod 8)** (612 primes): the mod-4 and mod-8 profiles fit **no** relation with up to two terms of the
  library, products included. They carry structure that these class numbers do not explain. **This is open and
  worth pursuing:** the next library to try is quartic characters and the class numbers of the biquadratic fields
  attached to p.

## 4. Inputs, the Auxiliary Control, and the three LLM statistics (E34)

The inputs:
* **LLM statistics.** The local model qwen3-vl 8B (via Ollama, on this PC) answered 140 prompts, giving 1,180 tokens.
  Of the 120 known-answer prompts, 95 were answered correctly. Per token: top-20 entropy, top-1 probability and
  logit gap. Calibration used even prompt ids and the held-out half used odd ids (560 tokens).
* **Simulated quantum outcomes.** Amplitude-estimation readouts for the triple (17, 19, 97).
* **Baselines.** A seeded uniform RNG and a counter.

They ran through the 5-part construct C5 (4 write bits) and the 96-plane construct C96 (8 write bits), in both
sequential and direct modes.

| ID | Prediction | Result |
|---|---|---|
| E34a | Auxiliary Control isolation | **PASS.** Every pinned pattern was bit-for-bit identical with the control running and without it, for all 6 sources, both constructs and both modes. The carrier followed the control in every step. |
| E34b | Lossless encoding | **PASS.** Every output decoded back to its input level (100%), so MI(output; input level) = H(input level) exactly (3.97 bits for entropy on C5, 7.34 on C96). The three LLM statistics give different streams. They share 2.76–2.96 bits pairwise on C5 and 5.21–5.98 on C96. |
| E34c | (exploratory) Source fingerprints | On windows of 32 outputs, a nearest-centroid rule identified **the quantum source 9/9 and the counter 9/9**. The three LLM statistics and the RNG were confused with one another (29/54 windows overall, chance 9/54). |

**What the engine shows about the inputs (C5, sequential).** The mean number of state bits that change from one input
to the next:

| source | bits changed per step |
|---|---|
| independent uniform input (RNG) | 1.98 (the expected value is 2) |
| LLM entropy | 1.79 |
| LLM gap | 1.76 |
| LLM top-1 | 1.69 |
| quantum samples (5 distinct outcomes) | 1.24 |
| counter | 0.21 |

So consecutive LLM tokens are measurably closer to each other than independent input is. Gray coding turns that
closeness directly into fewer state changes. The lag-1 mutual-information figures in `results/E34_streams.json` are
plug-in estimates and carry a known small-sample bias. The RNG shows 0.30 bits on C5 where the true value is 0, so
only differences above that level mean anything.

![bits changed per step by source](charts/p5_sources.png)

## 5. Quantum verification and the quantum loop (E35; exact simulation, no hardware)

Setup:
* **14 circuits:** 4 parts and 4 constructs, every write of every construct compiled separately, with L from 18 to
  576.
* **The marked set:** every tick t < 2^n whose value mod L is admissible.
* **The engine's prediction:** a = |marked| / 2^n, computed exactly.
* **The circuit:** compiled to OpenQASM 2.0 (amplitude estimation, 4 evaluation qubits), 13 to 23 qubits and up to
  2,426 gates, then executed gate by gate by the lab's statevector simulator. Run time: 27 minutes.

| ID | Prediction | Result |
|---|---|---|
| E35a | Simulated distribution = canonical_distribution(a, 16), total variation < 1e−9, and a write changes the oracle and the prediction follows | **PASS**, 14/14. Largest total variation 2.9 × 10^−14 (rounding only). Writes changed the marked set (for example 3 → 4 marked ticks for the (7,19) pair with the inner node 7, 97, 17), and the circuit followed. |
| E35b | Quantum loop: 10,000 shots per circuit fed into C5 match the exact Born distribution pushed through the engine | **PASS**, 14/14. Chi-square p from 0.16 to 0.96, all far above 0.001. |

So the engine's counting and a quantum circuit built from it agree to machine precision. Measurement records fed back
in come out exactly as the Born rule pushed through the engine predicts. This is a check of the compiler, the
simulator and the engine against each other, not a hardware result. The circuits for the triple and for one
construct at both writes are in `results/qasm/`, ready for a hardware run.

![the 14 circuits against the engine](charts/p5_quantum_check.png)

## 6. Before and after the engine (E36a–f)

This is Thomas's goal for the engine: relationships between the data before the engine and after it, so that the
outcomes of statistical inputs can be shaped in predictable ways. Engine: direct addressing.

| ID | Prediction | Result |
|---|---|---|
| E36a | Output pattern = Gray code of the input level | **FAIL as worded.** Exact on C5, for every held-out value of all 6 sources. On C96 the output is the Gray code **XOR a fixed constant**, (0,1,0,1,0,0,0,0), which is the pattern the construct has with no input written. It holds in that form for every value: 100%. |
| E36b | Affine tick law: X(w) = X(0) + Σ s_i Δ_i (mod L/2), with Δ_i from the data sheets by CRT | **PASS**, 202/202 constructs (C5, C96, 200 random), every write pattern. |
| E36c | Outputs predicted from the data sheets alone | **PASS.** Output tick and full class word of every plane, for every held-out input of every source, on both constructs: 100%, without building the construct. |
| E36d | Relations carried through | **PASS.** For every pair of LLM statistics, MI before = MI after exactly. The Hamming distance between any two outputs equals the Hamming distance of the inputs' Gray codes, for every pair of tokens. |
| E36e | Input and control both recoverable from the tick alone | **FAIL.** The control is recovered in every case (which half of the cycle the tick lies in). The input is not, because many writes leave the tick where it is. |

![mutual information before and after the engine](charts/p5_relations.png)

### The two output channels (new; proved, and measured on all 202 constructs)

The derivation behind E36b gives Δ_i ≡ −h_i (mod T_i/2), with h_i = gcd(T_i, lcm of the other periods)/2. So:

**Δ_i = 0 exactly when T_i divides the lcm of the other parts' periods.** In that case the write is a half turn of
part i (h_i = T_i/2). The part changes state, and the lock does not move in time. The engine therefore has two output
channels:
* **The state channel** (which state each part is in) carries **every** input bit, exactly (E36a, E36c).
* **The time channel** (where the lock's tick sits in the cycle) carries the bits of the **time-carrying parts**:
  those whose period does not divide the others'. Each such bit moves the tick by its own Δ_i, and the moves add.
  * In **C96**, every node's period divides the lcm of the others, so **the 96-plane lock never moves in time**. All
    input lives in its configuration.
  * In **C5**, one part is time-carrying (Δ = 576 of a half cycle of 1,440).

The Auxiliary Control lives in a third, separate place: the top half-cycle bit of the tick (E34a, E36e).

### Shaping (E36f, exploratory)

With plain binary coding and a free choice of which input bit drives which written part, the output tick is an
**increasing function of the input level** when the time shifts Δ_i are superincreasing and do not wrap around the
half cycle. Of 5,000 random constructs of 3–5 parts, **63 give such a strictly increasing map**. One example:
* parts: quad_17_19_97_193, an inner 6-plane node and an inner 6-plane node;
* input levels 0, 1, 2, 3 go to ticks 1,356, 7,404, 9,996 and 16,044 of a half cycle of 30,240.

That is an order-preserving, exactly predictable shaping map, read off the data sheets.

Rank correlation between input level and output tick: 0.87 on C5. It is undefined on C96, where the tick never moves.

![input level to output tick](charts/p5_shaping.png)

## What is new, what is borrowed, what is untested

* **New here (proved):**
  * the affine tick law, with Δ_i from the data sheets;
  * the two output channels, with the exact rule for which parts carry time;
  * the write-matrix rules for part-local writes;
  * the exact cause of parity-readout changes (only odd moves of parts with a nonzero class-number term);
  * the mod-4 vanishing for p ≡ 5 (mod 8).
* **New here (measured, exact):**
  * the parts catalog and data sheets;
  * direct addressing as an identity register (2,000/2,000);
  * the lock holding at 2 states for every write of every construct tested;
  * Auxiliary Control isolation;
  * lossless transfer of all three LLM statistics, and the before/after relations;
  * the LLM token-to-token closeness seen through the engine;
  * quantum and counter fingerprints;
  * 63 shaping constructs.
* **Borrowed:**
  * Theorem 2 and the node constructions (Thomas's node research);
  * the coupling law and lifted laws (Phase 4);
  * E18 (Phase 3) and Girstmair's digit-sum class-number results behind it;
  * the generalized CRT;
  * amplitude estimation (Brassard, Høyer, Mosca, Tapp 2002);
  * Gray codes.
* **Untested / open:**
  * hardware runs of `results/qasm/*.qasm`;
  * what the mod-8 profiles of p ≡ 1 (mod 8) encode;
  * shaping with more than 2 time-carrying bits (wanted: a construct family whose Δ_i are superincreasing at scale);
  * engines whose input changes the Auxiliary Control's partner channel;
  * statistics from other models and from more prompts.
