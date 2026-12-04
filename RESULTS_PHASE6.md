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

**Parts A and B are exact simulations on a classical computer. Parts C–E (sections 6–10) ran on real IBM quantum
computers: eight jobs on three machines.**

![class-number readout](charts/p6_class_number_readout.png)

**Score: 21 of 25 scored predictions passed:**
* 10 of 11 in simulation (Parts A–B);
* 4 of 4 on real hardware in Part C (first scored 3 of 4; see the correction in section 6);
* 5 of 8 in Part D;
* 2 of 2 in the E45 replication.

The four failures:
* **E40a:** its cause is a new law (section 4).
* **D2:** a broken qubit on ibm_fez.
* **D3a:** some moved circuits had more than 0.12 error.
* **D4a:** the leak is a local witness (section 8).

## Why quantum, said plainly

The CSE's native objects are what quantum algorithms work with:
* periods and half-cycle symmetry;
* the CRT;
* 2-adic levels.

With the LLM statistics (Phase 5), the engine carried every bit exactly. A deterministic map cannot add
information. With quantum circuits, the engine's predictions and the circuits agree to rounding, and (this phase)
its laws become quantum selection rules.

Not shown:
* any quantum advantage.

Hardware: the 4-qubit circuits ran on two real IBM machines (section 6).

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

![readout mitigation with the CSE ladder](charts/p6_mitigation.png)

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

![the CSE catalog by time-channel parts and ordered bits](charts/p6_cse_catalog.png)

## 6. Part C: real quantum hardware (E42) — 4 of 4 PASS (corrected; first scored 3 of 4)

Predictions committed (`a57ee11`) before any job was submitted.
* **Machines and runs:** two IBM Heron r2 machines, through Thomas's IBM Quantum Open-plan account. One job each:
  * ibm_kingston, job `dc8uhvg6hquc73a55ob0`;
  * ibm_marrakesh, job `dc8ufc247qes73binpm0`;
  * 24 circuits × 8,192 shots per job, 54 s of quantum time each.
* **Circuits:** the plane-17 Hit and class field readouts (4 tick qubits, 25–34 CZ gates after compiling for the
  machine), with and without the Auxiliary Control, and the two Hadamard tests (8 and 21 CZ gates).
* **Mitigation:** readout mitigated with 18 basis-state calibrations on the same physical qubits.
* **Records:** raw counts, job IDs, layouts, compiled QASM and each machine's calibration at run time are in
  `results/E42_hw_*.json`.

> **Correction (v1.4.0).** The first scoring (v1.3.0) applied each readout correction by **bit index**. The
> compiler's routing measures logical bits on different physical qubits in different circuits. On ibm_marrakesh the
> parity bit (k mod 2) was measured on qubit 39, whose readout flipped 0 → 1 in 14.8% of shots, but it was corrected
> with qubit 53's rates (0.3%).
> * The scoring now follows the physical qubit each bit was measured on (`E42.measmap`).
> * Both scorings are kept in `results/E42_hardware.json` (`first_scoring`).
> * The v1.3.0 diagnosis, that dephasing on a T2 = 42 µs qubit broke the selection rule, is **withdrawn**. The cause
>   was the readout fault plus Claude's mapping error.
> * The v1.3.0 observation E42e, "leakage tracks error", is **withdrawn** too: it came from the same error.

| | exact | ibm_kingston | ibm_marrakesh | prediction |
|---|---|---|---|---|
| P(8), Hit field | 0.0625 | 0.0564 | 0.0648 | in [0.0352, 0.0977] |
| class number 8·√P(8) | **2** | 1.90 → **2** | 2.04 → **2** | rounds to 2 |
| Hit count 8(1 − √P(0)) | **6** | 6.10 → **6** | 5.67 → **6** | rounds to 6 |
| odd-frequency weight, Hit field | 0 | 0.027 | 0.026 (first scoring: 0.167) | ≤ 0.10 |
| odd-frequency weight, class field | 0.375 | 0.412 | 0.389 (first scoring: 0.452) | in [0.30, 0.45] |
| Auxiliary Control: TV with vs without X, Hit / class | 0 / 0 | 0.024 / 0.040 | 0.031 / 0.020 | ≤ 0.05 |
| Hadamard test P(0), Hit / class | 1 / 0.625 | 0.981 / 0.598 | 0.915 / 0.584 | ≥ 0.90 / [0.55, 0.70], gap ≥ 0.25 |
| TV of the Hit readout from exact (mitigated) | 0 | 0.053 | 0.083 (first scoring: 0.190) | (E42e) |

![plane 17 on IBM hardware](charts/p6_hardware.png)

* **E42a — PASS on both machines. A real quantum computer read the class number.** On both machines, the
  middle-frequency probability rounds to h(−51) = 2 and the zero line rounds to the Hit count 6.
* **E42b — PASS on both (first scored as a FAIL on ibm_marrakesh; see the correction).** Both machines kept the
  selection rule: odd weight 0.027 and 0.026 against an exact 0.
* **E42c — PASS on both machines.** The Auxiliary Control (X on the top qubit) changed the readouts by at most 0.040.
* **E42d — PASS on both machines.** The Hadamard tests gave 0.981 and 0.915 for the Hit field (exact 1) and 0.598
  and 0.584 for the class field (exact 0.625). Theorem 2's half-turn values held on hardware.

## 7. Part D: more hardware (E43) — 5 of 8 PASS; and the E45 replication — 2 of 2 PASS

Predictions committed before every job:
* Part D (`c13c2a7`);
* the D2r and D3 addendum (`b85e3bd`), after D1, D2 and D4 had run;
* E45 (`ea505ac`).

Readout mitigation follows the physical qubit.

| job | machine | job ID | quantum time |
|---|---|---|---|
| D1 | ibm_marrakesh | `dc8upcco36ts73d1q5b0` | 54 s |
| D2 | ibm_fez | `dc8upuso36ts73d1q6og` | 53 s |
| D2r | ibm_fez | `dc8us8co36ts73d1qdm0` | 53 s |
| D3 | ibm_kingston | `dc8utaa47qes73bip0mg` | 89 s |
| D4 | ibm_kingston | `dc8uqrco36ts73d1q9b0` | 11 s |
| E45 | ibm_kingston | `dc8uv4247qes73bip4h0` | 54 s |

All raw data are in `results/E43_hw_runs.json`, the scores in `results/E43_hardware.json`.

| ID | result | verdict |
|---|---|---|
| D1 | ibm_marrakesh again on the E42 layout: h 1.97 → 2, Hit count 5.68 → 6, odd 0.058, Auxiliary Control 0.025 / 0.032, Hadamard 0.913 / 0.583. Qubit 39's readout fault is still there (0 → 1 in 15.8% of shots). | **PASS** (reproduced) |
| D2 | ibm_fez: qubit 123 read 1 in about 97% of shots with **nothing applied to it** (IBM's listed readout error: 0.006). Every test that used it failed. | **FAIL** |
| D2r | ibm_fez without qubit 123: h 2.05 → 2, Hit count 5.86 → 6, odd 0.055 / class 0.391, Auxiliary Control 0.015 / 0.034, Hadamard 0.973 / 0.600 | **PASS** (a third machine) |
| D3a | The 32 moved readouts (same exact answer, different circuits) had errors of 0.054–0.148, so 4 of 32 were above 0.12. | **FAIL** |
| D3b | **Write averaging.** The average of the 16 moves beat the single circuit at equal shots: Hit 0.064 vs 0.094 (−32%), class 0.085 vs 0.099 (−14%). | **PASS** |
| D4a | Plane 257 on 8 qubits (298 CZ): the leak (0.095) predicted P(0) = 0.088, but the hardware gave 0.014 (exact 0.108). | **FAIL** (cause below: the local-witness law) |
| D4b | Auxiliary Control at 8 qubits: P(0) 0.0136 vs 0.0114, odd weight 0.095 vs 0.101 | **PASS** |
| PS | Post-selection on the even outcomes brought all 28 Hit readouts closer to exact. | **PASS** |
| E45a | The o ≡ 3 (mod 4) moves were again the worst, in both fields: Hit 0.121 vs 0.088, class 0.126 vs 0.096, combined p = 0.0006. | **PASS** (replicated) |
| E45b | Distance to the consensus tracked the true error: r = 0.84 (Hit), 0.41 (class). | **PASS** (replicated) |

![each move's error, two jobs](charts/p6_moves.png)

**At 8 qubits the class number is not readable on today's hardware.** The circuit's 298 CZ gates leave the 7-qubit
interior about 6% intact (from P(0): (0.0136 − 1/128) / (0.1077 − 1/128)). The reading 128·√P(128) = 13.0 is near
the scrambled value 11.3, not the exact 6. The plane-17 circuits (25–42 CZ) are where the hardware is today.

![the class number read on every hardware job](charts/p6_hardware_jobs.png)

## 8. Part E: what all the hardware runs show together (E44; exploratory)

This analysis covers all 86 readouts from the eight jobs. These questions were asked after the data were seen. Only
the move pattern (E45) was then tested on fresh data. Script: `experiments/e44_hardware_analysis.py`; record:
`results/E44_hardware_analysis.json`.

### Relationships found

1. **The local-witness law (new; exact).** In a field that ignores the top qubit (every Hit field, by Theorem 2's
   half-turn invariance), the odd-frequency weight depends **only on that top qubit**.
   * **Check:** with the top qubit clean and *any* state on the other qubits, the odd weight is ≤ 4·10⁻³³. Dephasing
     the top qubit by ε gives an odd weight of exactly ε.
   * **Reason:** the inverse QFT reads the parity bit k mod 2 from the top qubit alone.
   * **Consequences:**
     * the leak is a single-qubit probe, not the global noise gauge E40b suggested in simulation;
     * it explains D4a, where the leak was 0.095 while the 8-qubit interior was about 94% scrambled;
     * it explains why both E42 machines leaked the same 0.026–0.027 although their overall errors differed;
     * on hardware the leak (0.027–0.10) is larger than idle T2 dephasing alone predicts (0.010–0.062), because it
       also counts the gate and readout errors of that one qubit.
2. **The engine's checks found broken qubits that IBM's listed calibration missed.** With no calibration needed:
   * **Marrakesh qubit 39:** the raw-minus-corrected odd weight equals that qubit's 0 → 1 readout rate (0.142 vs
     0.148 in E42; 0.145 vs 0.158 in D1). The listed rate was 0.020.
   * **Fez qubit 123:** stuck reading 1, so the raw class-field odd weight came out 0.97 (exact 0.375) and the class
     Hadamard test 0.02 (exact 0.625). The listed readout error was 0.006.
3. **The hardware's noise is mostly one number.** Each readout ≈ F·exact + (1 − F)·uniform. Fitting that single F
   leaves a median error of 0.058, against a raw median of 0.100.
4. **Three engine-supplied corrections help on real hardware:**

   | correction | readouts | improved | median error before → after |
   |---|---|---|---|
   | post-selection (drop the odd outcomes the selection rule forbids) | 44 Hit | 44 | 0.092 → 0.076 |
   | leak-inversion (undo uniform noise using F from the leak) | 44 Hit | 44 | 0.092 → 0.077 |
   | mirror symmetrisation, P(k) ↔ P(−k), valid for every real field | 86 | 82 | 0.100 → 0.081 |

5. **Write averaging and the move fingerprint.**
   * The 16 moves of a field compile to the identical gate list (28 CZ and 62 single-qubit pulses for Hit; 42 and 99
     for class); only virtual Z angles differ.
   * Even so, each move's error is a reproducible **fingerprint**: r = 0.87 between two separate jobs, in both fields.
   * Moves with o ≡ 3 (mod 4) are worst (found in D3, replicated in E45).
   * For the class field, the error follows the moved field's weight on Walsh terms of two or more qubits (r = 0.70);
     for the Hit field that relation is weak (0.29), so **the mechanism is open**.
   * Averaging the moves cancels much of the error (D3b).
   * The consensus ranks moves without the answer.

![the three dials on every hardware readout](charts/p6_dials_hardware.png)

### Looked for and not found
* **Noise-fixed lines.** Outcomes whose exact probability is 1/2^n cannot be moved by uniform noise, but on hardware
  they moved as much as the others (0.0128 vs 0.0134). The noise is not uniform enough for this to work as a design
  rule.
* **The leak as a global fidelity gauge** (E40b in simulation): the leak and the fitted F correlate at only 0.46 on
  hardware. Relationship 1 explains why.

## 9. Shaping what comes out: the dials, as the hardware now supports them

The relationships above turn into rules for preparing a quantum input through the engine, so that the output arrives
at a predicted value with less error:

* **Choose the field so the engine supplies a symmetry.**
  * A half-turn-invariant (Hit-type) field gives a selection rule for free; post-selecting on it helped 44 of 44
    readouts.
  * Every real field also gives the mirror symmetry.
* **Use the untouched top qubit as a sentinel.** Its leak is that qubit's error alone, read without knowing the
  answer.
  * Raw-minus-corrected leak gives that qubit's readout fault.
  * A run whose sentinel or Hadamard checks are far off (Fez qubit 123) is flagged before anyone trusts its answer.
* **Use writes as compile variants.** A move changes the circuit but provably not the answer.
  * Averaging over moves cut error by 14–32% at no extra shots.
  * The consensus finds the bad moves without the answer.
  * On a given layout, the fingerprint says which moves to avoid; on ibm_kingston, o ≡ 3 (mod 4).
* **Map corrections by physical qubit.** This is the lesson of the E42 correction: a readout calibration is only valid
  for the physical qubit it measured.
* **Stay inside the hardware's depth.** 4-qubit fields (25–42 CZ) come out within 0.05–0.10 of exact; an 8-qubit
  field at 298 CZ is about 94% scrambled.

## 10. Where the engine fits best in quantum systems

Ranked by what the evidence supports. In every case the engine supplies **circuits whose exact output is known in
advance and that carry their own symmetry checks**, at a size the hardware can run.

1. **Verification and benchmarking with exactly known answers.**
   * **The gap:** standard benchmarks either have answers that are hard to compute classically, or are random
     circuits whose output only an expensive classical simulation can check.
   * **What the engine adds:** families of structured circuits (Fermat planes at 4, 8 and 16 qubits; product fields
     at larger sizes) with exact spectra from data sheets. Their lines carry number-theoretic signatures, such as the
     class number, that are easy to recognise and hard to hit by accident.
   * **On hardware:** the plane-17 family was read correctly on three IBM machines.
2. **Built-in error detection and run health checks.** Symmetry verification is a known technique (borrowed); what
   the engine adds is the symmetry itself, exact and without designing one per algorithm.
   * The sentinel qubit and the Hadamard check found two qubit faults that IBM's listed calibration did not show.
   * Listed calibration data go stale between refreshes, and a check inside the run does not.
3. **Variance reduction from provably equivalent circuits.** This is randomized compiling's idea (borrowed), with the
   variants coming from the engine's writes. The variants can be ranked by consensus, and their error fingerprint
   says which to avoid on a layout.
4. **Readout and calibration standards.** The known-answer ladders of E40 work, provided they are mixed-family (the
   low-bit law) and mapped by physical qubit.

**Where it does not fit, as far as Phase 6 shows:** computational speed-up. Every field here is classically computable
from the engine's data sheets, which is what makes the answers known. That is the point for verification and the
limit for advantage. No quantum advantage is claimed.

## What is new, what is borrowed, what is untested

* **New here (proved and measured exactly):**
  * a quantum measurement that returns the lab's class-number law (E37b);
  * the Hit-field selection rule from Theorem 2 (E37d);
  * the low-bit write-invariance law and its consequence for calibration;
  * the mixed-family ladder rule;
  * selection-rule leakage as a noise gauge (in simulation; on hardware it is a single-qubit probe, section 8);
  * the CSE toolkit;
  * the shaping census;
  * the class number read on real IBM quantum hardware, on three machines (E42a, D1, D2r);
  * the local-witness law: the selection-rule leak measures only the untouched top qubit (section 8);
  * engine checks that found qubit faults the listed calibration missed (Marrakesh qubit 39, Fez qubit 123);
  * write averaging as an accuracy dial on hardware (D3b), and the reproducible move fingerprint (E45).
  * field dials and the shaping table (writes as phase dials, an exact convolution law);
  * the Auxiliary Control as a single-qubit operator, with Hadamard-test values from Theorem 2;
  * the 2-adic write law as qubit locality.
* **Borrowed:**
  * the QFT, phase oracles, the Hadamard test;
  * tensored readout-error mitigation;
  * symmetry verification by post-selection;
  * randomized compiling (averaging over equivalent circuits);
  * the shift and convolution theorems;
  * Girstmair's digit-sum class-number results behind E18;
  * reduced binary quadratic forms;
  * Fermat primes.
* **Untested / open:**
  * a readable 8-qubit field on hardware (298 CZ is too deep today; a cheaper oracle is needed);
  * why the o ≡ 3 (mod 4) moves are worse (the class field's Walsh weight explains part of it);
  * what the k = m/4 and m/8 lines encode;
  * parts with small time shifts;
  * gate-noise mitigation for deep oracles.
