# Phase 6 results: the Chilzer State Engine meets quantum systems

The **Chilzer State Engine (CSE)** is the state engine of this lab:
* certified two-state parts, coupled by the coupling law;
* written by direct addressing;
* read through two output channels;
* with the Auxiliary Control choosing the read phase.

Built in Phase 5 (RESULTS_PHASE5.md).

Predictions: [PREDICTIONS_PHASE6.md](PREDICTIONS_PHASE6.md), committed before the runs:
* Part A (E37–E39): commit `af647c2`;
* Part B (E40–E41): commit `fb409d8`, after Part A started and before Part B ran.

Code:
* `lab/qfields.py`: fields on a qubit register, compiled to OpenQASM 2.0; the gate-by-gate simulator with Pauli noise.
* `lab/cse.py`: the CSE toolkit.

Records: `results/E37_E39_fields.json`, `E40_accuracy.json`, `E41_cse.json`, `E41c_three_bit_orders.json`.

Credits:
* **Thomas:** the name; the direction (dials and controls that shape input data and adjust for accuracy, aimed at
  the fields and consistent states a quantum machine uses, tested both ways); the Auxiliary Control; Theorem 2.
* **Claude:** built and ran everything here.

**Every quantum result here is an exact simulation on a classical computer. None is a hardware run.**

![class-number readout](charts/p6_class_number_readout.png)

**Score: 10 of 11 scored predictions passed.** E40a failed. Its cause is a new law, given in section 4.

## Why quantum, said plainly

The CSE's native objects are what quantum algorithms work with:
* periods and half-cycle symmetry;
* the CRT;
* 2-adic levels.

With the LLM statistics (Phase 5), the engine carried every bit exactly. A deterministic map cannot add
information. With quantum circuits, the engine's predictions and the circuits agree to rounding, and (this phase)
its laws become quantum selection rules.

Not shown:
* any hardware result;
* any quantum advantage.

## The bridge: Fermat planes fill a qubit register

Planes 17, 257 and 65537 are full-reptend in base 10. For a Fermat prime, every non-residue is a primitive root, and
(10/p) = −1. Their periods are 16, 256 and 65,536, so one full cycle is exactly a 4-, 8- or 16-qubit register:
* tick t is the basis state |t⟩;
* tick bit j is qubit j.

On that register:
* a **field** is a sign pattern over the ticks: the Hit field (−1)^Hit(t), the class field (−1)^class(t), or a
  product of planes at written offsets;
* the **Auxiliary Control** (the half-turn) is **one X gate on the top qubit**;
* a **write** is an adder.

## 1. Class numbers read by a quantum measurement (E37) — 4 of 4 PASS

Circuit: Hadamards, the Hit field as a phase oracle, the inverse QFT, measure.
* p = 17 and 257: compiled to QASM and run gate by gate.
* p = 65537: the field as an exact diagonal and an exact FFT.

| | p = 17 | p = 257 | p = 65537 |
|---|---|---|---|
| Hits H (predicted (m + 2)/3) | 6 | 86 | 21,846 |
| class number h(−3p), by reduced forms | 2 | 6 | 138 |
| P(k = m/2) measured | 0.0625 | 0.0021972656 | 1.7736107e−05 |
| predicted (2h/m)² | 0.0625 | 0.0021972656 | 1.7736107e−05 |
| P(k = 0), measured = predicted (1 − 2H/m)² | 0.0625 | 0.1076660 | 0.1110975 |
| largest odd-k probability, over every dial checked | 0 | 0 | 0 |

* **E37a PASS.** Total variation from the data-sheet spectrum: 6 × 10^−16 and 1.3 × 10^−15 for the circuits.
* **E37b PASS.** The probability of reading the middle frequency **is the class number h(−3p)**, squared and scaled.
  It matched to rounding for all three planes. The class numbers were counted independently, from reduced binary
  quadratic forms.
* **E37c PASS.**
* **E37d PASS: a selection rule from Theorem 2.** The Hit field is unchanged by the half-turn, because
  r → p − r keeps 3 | p + r. So every odd frequency has probability exactly zero, at every dial: the lowest bit of
  the readout is always 0. Checked at all 16 and 256 dials of the circuits, and at 200 dials of p = 65537.
* **E37e (open):** the k = m/4, m/8 and 3m/8 lines and the class field's lines are recorded in the JSON (for example, Hit
  field of p = 257: P(m/4) = 0.0012207, P(m/8) = 0.0013045, P(3m/8) = 0.0040666). What they encode is the E33c
  question, still open. The class field's odd-frequency total is exactly H/m (E39b).

## 2. Field dials: writes shape interference (E38)

**E38a — PASS.** Moving a whole field, whether a single plane (every offset of 17 and 257, 200 seeded offsets of
65537) or the 17 × 257 product (all 256 joint moves), changed no outcome probability. Largest change: 1.2 × 10^−15.

**E38b — PASS.** The convolution formula, built from the single-plane data sheets with the writes entering as
phases, predicted the measured spectrum:
* all **4,096** writes of 17 × 257, Hit and class fields, simulated gate by gate: largest total variation
  3.1 × 10^−14;
* 200 seeded writes of the 16-qubit triple 17 × 257 × 65537 (exact): 7.5 × 10^−12.

So relative offsets are **phase dials on interfering terms**, exactly as the data sheets say.

**E38c — the shaping table (exploratory).** For every target frequency, the best probability that writes can put
on it:
* **Hit fields (17 × 257):**
  * the 4,096 writes produce only **8 distinct spectra**, so the dial has exactly 8 settings;
  * the largest gain is at k = 88 (and its mirror 168): from 0.00053 unwritten to **0.1004** with write (0, 1),
    a factor of 189;
  * on 34% of frequencies the best write more than doubles the unwritten probability.
* **Class fields:**
  * 16 distinct spectra;
  * the k = 0 line (0.198) cannot be moved, as section 4's low-bit law requires;
  * gains are smaller (largest +0.022, at k = 112), but 74% of frequencies can be more than doubled.

![field dials](charts/p6_field_dials.png)

## 3. The Auxiliary Control and the 2-adic levels as qubits (E39)

**E39a — PASS.** X on the top qubit, the Auxiliary Control, changed no outcome probability (largest change
exactly 0) for the Hit and class fields of all three planes. It multiplied every amplitude by exactly (−1)^k.

**E39b — PASS.** Hadamard tests of the Auxiliary Control, measured against prediction:

| field | p = 17 | p = 257 | p = 65537 |
|---|---|---|---|
| Hit: P(ancilla 0), predicted 1 | 1 | 1 | 1 |
| class: P(ancilla 0), predicted 1 − H/m | 0.625 | 0.6640625 | 0.66665649 |
| class: odd-frequency total, predicted H/m | 0.375 | 0.3359375 | 0.33334351 |

Both rows come from Theorem 2 on the register. The half-turn keeps every Hit, so the Hit field is exactly invariant.
At every Hit tick it flips exactly one of the two class bits, so the class field's overlap with its half-turned self
is 1 − 2H/m.

**E39c — PASS.** All **65,805** writes (every h of all three planes, Hit and class fields) left the reduced state of the
qubits below v2(h) exactly unchanged: bound 0. For every write, at least one field changed at level v2(h). The 2-adic
law of Phase 5 (E33b) is, on qubits, this statement: **a write with 2-adic level j acts only on qubits j and
above.**

## 4. Accuracy: CSE known-answer ladders for noisy quantum machines (E40; simulated noise)

**E40a — FAIL as committed.**
* The committed ladder: 24 Hit-product fields at seeded writes.
* What happened: it gave **no variation at all** in the exact marginals of bits 0–4 of the readout. So the readout
  flip rates of those bits could not be fitted (worst error 0.89, against the 0.01 allowed). Mitigating with those
  rates made every held-out result worse (0 of 26 improved).
* The first run of the script stopped at that fit, before producing any result: the least-squares solver failed on
  the degenerate ladder. The fit was replaced by a minimum-norm solve, which reports the rates it cannot separate,
  and the committed ladder was run unchanged.

**Why: the dials cannot touch the low bits (new law, derived after the failure and checked on all 4,096 writes of
every product type).**
* The distribution of the low j bits of a spectral readout depends only on the field's autocorrelation at shifts
  that are multiples of N/2^j.
* For a product of planes 17 and 257 on 256 ticks, shifts that are multiples of 16 leave plane 17 unchanged (its
  period is 16). An autocorrelation does not depend on where the field starts.
* So **writes cannot change the low 4 bits' distribution**. With plane 17's Hit field, which repeats every 8 ticks by
  the half-turn rule, the blind range reaches bit 4.
* Measured range of each bit's marginal over all 4,096 writes:
  * exactly 0 for bits 0–3 in all four product types;
  * bit 4 exactly 0 whenever plane 17 carries its Hit field;
  * 0.01–0.05 for the higher bits.

This is the other face of E38a. The same invariance that makes the fields stable makes a one-family ladder blind.

**Mixed-family ladder (exploratory, run after the failure).**
* The ladder mixes families: planes 17 and 257 alone (Hit and class) and all four product types.
* Every bit becomes identifiable. Worst rate error 0.013, just above the 0.01 that had been set for the committed
  ladder.
* Mitigation then improved **24 of 24** held-out circuits. Mean total variation fell from 0.156 to 0.058; sampling
  alone (20,000 shots, no noise) gives 0.034.
* Design rule for CSE calibration: **a ladder must span families, not writes.**

**E40b — gate noise (exploratory).** Depolarizing noise with p2 = 0.001–0.03 on two- and three-qubit gates (p1 =
p2/10), plus the readout noise above.
* The 8-qubit field circuits are deep (about 1,760 gates), and even at p2 = 0.001 the readout is largely scrambled:
  total variation 0.45–0.64 from the exact answer.
* **Selection-rule leakage is a noise gauge.** The odd-frequency weight, exactly 0 without noise (E37d), rose to
  0.41–0.51. Across circuits and noise levels it tracked the true error with correlation 0.83. Reading it needs no
  knowledge of the answer.
* **Write averaging** over 16 whole-field moves gave no gain over one write at equal shots (0.47 vs 0.46 at
  p2 = 0.001; equal within the spread at the higher levels).
* **The Auxiliary Control under noise.** With and without the control, the readouts differ by no more than the same
  circuit run twice (for example 0.091 and 0.087 vs 0.092 at p2 = 0.001). Its invariance survives noise
  statistically.
* **Hardware takeaway.** These oracles are too deep for today's devices. The 4-qubit circuits for p = 17 are the
  realistic hardware candidates.

## 5. The CSE toolkit and shaping at scale (E41)

**E41a — PASS.** `lab/cse.py` predicts everything from the data sheets alone, without building the construct:
* both ticks;
* every part's state;
* the pinned pattern;
* the class words of every plane, under either Auxiliary Control phase.

It agrees with the engine on **2,000 of 2,000** seeded constructs of 2–5 parts, every write pattern.

**E41b (exploratory).** Exhaustive search, from the data sheets alone, of all **2,619,785** constructs of 3–5 catalog
parts (in catalog order):

| time-carrying parts | constructs |
|---|---|
| 0 | 1,352,725 |
| 1 | 1,102,356 |
| 2 | 161,866 |
| 3 | 2,838 |

* **17,291** constructs give a 2-bit ordered shaping map (input level → rising output tick).
* **None** gives a 3-bit one. The follow-up (`e41c`) tried every assignment of the 3 bits to the 3 time parts under
  both binary and Gray coding, on all 2,838 candidates, and found none.
* **Why:** each time shift is one of 19 fixed fractions of the half cycle, from 1/9 to 6/7. An ordered 3-bit map
  needs the two smaller shifts to sum to less than the largest, and all three to fit in one half cycle from the
  starting tick. Within any one construct the three fractions never meet both conditions.
* **Design target:** parts whose time shifts are small fractions of the cycle (large private cycle factors) would
  open ordered shaping of 3 or more bits.

## What is new, what is borrowed, what is untested

* **New here (proved and measured exactly):**
  * a quantum measurement that returns the lab's class-number law (E37b);
  * the Hit-field selection rule from Theorem 2 (E37d);
  * the low-bit write-invariance law and its consequence for calibration;
  * the mixed-family ladder rule;
  * selection-rule leakage as a noise gauge;
  * the CSE toolkit;
  * the shaping census.
  * field dials and the shaping table (writes as phase dials, an exact convolution law);
  * the Auxiliary Control as a single-qubit operator, with Hadamard-test values from Theorem 2;
  * the 2-adic write law as qubit locality.
* **Borrowed:**
  * the QFT, phase oracles, the Hadamard test;
  * tensored readout-error mitigation;
  * the shift and convolution theorems;
  * Girstmair's digit-sum class-number results behind E18;
  * reduced binary quadratic forms;
  * Fermat primes.
* **Untested / open:**
  * hardware runs of the saved QASM (`results/qasm/E37_hit_p17.qasm`, `E39_hadamard_*_p17.qasm`);
  * what the k = m/4 and m/8 lines encode;
  * parts with small time shifts;
  * gate-noise mitigation for deep oracles.
