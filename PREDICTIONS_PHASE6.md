# Phase 6 predictions: the Chilzer State Engine meets quantum systems

Written 2026-12-03 and committed **before any Phase 6 experiment runs**. Failed predictions will be reported as
failures in RESULTS_PHASE6.md. The **Chilzer State Engine (CSE)** is the state engine of this lab, built from certified
two-state parts coupled by the coupling law, with direct addressing, two output channels and the Auxiliary Control
(Phase 5). The name, the goal (dials and controls that shape input data and adjust for accuracy, aimed at the
fields and consistent states a quantum machine uses), the Auxiliary Control and Theorem 2 are Thomas's.

All quantum results in Part A are **exact simulations** on a classical computer (the lab's gate-by-gate statevector
simulator), not hardware runs.

## Definitions

* **Fermat planes.** p = 17, 257, 65537 are full-reptend in base 10: (10/p) = (2/p)(5/p) = (+1)(−1) = −1, and for a
  Fermat prime every non-residue is a primitive root. Their periods m = p − 1 = 2^n (n = 4, 8, 16), so one period
  is exactly an n-qubit register, tick t = basis state |t⟩, and tick bit j = qubit j.
* **Fields.** On the register, the **Hit field** is f(t) = (−1)^Hit(t) and the **class field** is g(t) = (−1)^c(t), where
  Hit(t) = [3 | p + r(t)], c(t) = [6 | p + r(t)], r(t) = 10^(t + dial) mod p (dial 0 unless written).
  A field state is |f⟩ = 2^(−n/2) Σ_t f(t) |t⟩: prepared by H on every qubit and a phase oracle.
* **Spectral readout.** Apply the inverse QFT of `lab/qcompile.py` and measure: P(k) = |F(k)|², F(k) = (1/m) Σ_t f(t)
  e^(−2πi k t/m) (the circuit's convention is checked by `tests/test_qfields.py` before any experiment, not fitted).
* **Writes on fields.** Writing plane p at offset o replaces f_p(t) by f_p(t + o). The **Auxiliary Control** is the
  half-turn o = m/2, which on the register is one X gate on the top qubit.
* **Hadamard test** of a unitary U on |f⟩: ancilla in |+⟩, controlled-U, H on the ancilla, measure; P(ancilla 0) =
  (1 + Re⟨f|U|f⟩)/2.

## Derivations (written before the runs)

**Hit count.** Hit(t) iff r ≡ −p (mod 3). For Fermat p > 3, p ≡ 2 (mod 3), so Hits are the r ≡ 1 (mod 3) in
[1, p − 1]: H = (p + 1)/3 = (m + 2)/3, giving 6, 86, 21846.

**Middle line (E18 + QFT).** F(m/2) = (1/m) Σ f(t)(−1)^t = (1/m)[Σ(−1)^t − 2 Σ Hit(t)(−1)^t] = −2δ(p)/m, where
δ(p) = even-minus-odd Hits = −(3/p) h(−3p) (E18). For p ≡ 17 (mod 24), (3/p) = −1, so
**P(m/2) = (2h(−3p)/m)²**. The class numbers, counted independently by reduced binary quadratic forms, are
h(−51) = 2, h(−771) = 6, h(−196611) = 138.

**Zero line.** F(0) = (1/m) Σ f(t) = 1 − 2H/m.

**Half-turn selection rules (Theorem 2 on the register).** Since 10^(m/2) ≡ −1 (mod p), r(t + m/2) = p − r(t).
* Hit(t + m/2) iff 3 | 2p − r iff r ≡ 2p ≡ −p (mod 3) iff Hit(t). So **the Hit field is half-turn invariant**:
  f(t + m/2) = f(t).
  * Hence ⟨f|X_top|f⟩ = 1.
  * Since translation by m/2 multiplies F(k) by (−1)^k, **F(k) = 0 for every odd k**: the lowest bit of the spectral
    readout is always 0.
* For a Hit tick, p + r and 2p − r have opposite parity (they differ by p − 2r, which is odd). So exactly one of
  c(t), c(t + m/2) is 1, and at non-Hit ticks both are 0. Hence
  ⟨g|X_top|g⟩ = (1/m) Σ (−1)^(c(t) + c(t + m/2)) = **1 − 2H/m**, and the class field's total odd-k probability is
  exactly **H/m**.

**Writes as adders (2-adic law on qubits).** Translation by h = 2^j·u (u odd) adds 2^j·u to t. No carry reaches bits
below j, so qubits 0 … j − 1 are untouched: their reduced state is exactly unchanged by the write.

**Shift and convolution (E38).**
* Moving the whole field by o multiplies F(k) by e^(2πi k o/m), so every P(k) is unchanged.
* For a product field f_17(t + o_1)·f_257(t + o_2) on the 8-qubit register (f_17 repeats 16 times), F is the
  convolution of the two planes' spectra with the write phases:
  F(k) = Σ_j F_17(j) e^(2πi j o_1/16) · F_257(k − 16j) e^(2πi (k − 16j) o_2/256).
  So relative offsets act as **phase dials** on interfering terms.

## Part A: fields and spectra (E37–E39)

| ID | Prediction | Fails if |
|----|------------|----------|
| E37a | For p = 17 and 257 (circuits compiled to OpenQASM 2.0, run gate by gate) and p = 65537 (field applied as an exact diagonal on 16 qubits, then the inverse QFT; labelled so), the measured distribution of the Hit field equals |FFT(f)/m|² with total variation < 1e−9. | TV ≥ 1e−9. |
| E37b | Class numbers read by a measurement: P(k = m/2) = (2h(−3p)/m)² = 0.0625, 0.002197265625, 1.7736107110977173e−05 (h = 2, 6, 138 by reduced forms), each to 1e−12. | Any difference > 1e−12. |
| E37c | P(k = 0) = (1 − 2H/m)² with H = (m + 2)/3: 0.0625, 0.107666015625, 0.1110975481569767, to 1e−12. | Any difference > 1e−12. |
| E37d | Selection rule: for the Hit field, P(k) = 0 (< 1e−12) for every odd k, at every dial. | Any odd k with P ≥ 1e−12. |
| E37e | Open, no prediction: the lines k = m/4 and m/8 (all Fermat primes are ≡ 1 mod 8, the class left unexplained in E33c), and the class field's middle line, are measured and reported. | (Exploratory.) |
| E38a | Writes that move a whole field (every plane by the same offset) leave every P(k) unchanged (< 1e−12), for every offset, for single planes and for products. | Any change ≥ 1e−12. |
| E38b | For every write (o_1, o_2) of the product field 17 × 257 (all 16 × 256 = 4,096 writes, simulated gate by gate), and for 200 seeded writes of 17 × 257 × 65537 (exact diagonal, 16 qubits), the measured spectrum equals the convolution formula from the single-plane data sheets, TV < 1e−9. | TV ≥ 1e−9. |
| E38c | Open, no prediction (shaping table): for each target frequency k, the maximum P(k) reachable by writes, the writes that reach it, and the gain over the unwritten field. | (Exploratory.) |
| E39a | The Auxiliary Control (X on the top qubit) changes no P(k) (< 1e−12) for the Hit and class fields of all three planes, and multiplies F(k) by (−1)^k. | Any change ≥ 1e−12, or a different factor. |
| E39b | Hadamard test of X_top (circuits for p = 17 and 257, exact for 65537): P(ancilla 0) = 1 for every Hit field, and (1 + (1 − 2H/m))/2 = 0.625, 0.6640625, 0.666656494140625 for the class fields, to 1e−12. The class field's odd-k total = H/m. | Any difference > 1e−12. |
| E39c | For every write h = 1 … m − 1 of each field, the reduced state of qubits 0 … v2(h) − 1 is unchanged (trace distance < 1e−12), and for at least one field the reduced state of qubits 0 … v2(h) changes. | A change below v2(h), or no field changing at level v2(h). |

## Part B: accuracy and the CSE toolkit (E40–E41)

Written 2026-12-03, after Part A started and before E40 or E41 runs.

**Noise (simulation only).** `lab/qfields.sample_noisy` runs the same QASM with Pauli noise by trajectories:
depolarizing probability p1 after each one-qubit gate and p2 on every qubit of each two- or three-qubit gate, plus
readout bit flips (0 → 1 with probability e0_j, 1 → 0 with e1_j, independent per measured bit j).

**CSE known-answer ladders.** Circuits whose exact output distribution the engine gives in advance: the spectral
readouts of 8-qubit fields (E37–E38).
* Calibration ladder: 24 product fields 17 × 257 (Hit) at seeded writes (seed 40).
* Held-out set: 24 product fields 17 × 257 (class) at seeded writes, plus the Hit and class fields of plane 257
  alone.
* 20,000 shots per circuit.

**Mitigation (borrowed: tensored readout-error mitigation).** For each bit j, the exact marginal P_j(1) of every ladder
circuit is known, and the observed marginal is q_j = e0_j + (1 − e0_j − e1_j) P_j(1). A least-squares line through
the ladder gives e0_j and e1_j. The inverse of the 2 × 2 matrices, applied bit by bit, corrects every held-out
histogram.

| ID | Prediction | Fails if |
|----|------------|----------|
| E40a | Readout noise only (e0_j, e1_j seeded in [0.01, 0.08]): every fitted e0_j, e1_j is within 0.01 of the true value. For **every** held-out circuit, total variation from the exact distribution is lower after mitigation than before. | Any fitted rate off by more than 0.01, or any held-out circuit not improved. |
| E40b | Open, no prediction (gate noise, p2 in {0.001, 0.003, 0.01, 0.03}, p1 = p2/10, plus the readout noise of E40a): (1) **selection-rule leakage**: the odd-k weight of Hit-field readouts, which is exactly 0 without noise (E37d), as a noise gauge that needs no knowledge of the answer, and how it tracks the true error; (2) **write averaging**: averaging over 16 whole-field moves (identical exact spectra, E38a) against one write at the same total shots; (3) the Auxiliary Control's invariance (E39a) under noise. | (Exploratory.) |
| E41a | `lab/cse.py` (the CSE toolkit: data sheets → predicted output tick, class words of every plane and pinned pattern, for any parts and writes, in direct mode, without building the construct) agrees with `lab/engine.Construct` on 2,000 seeded constructs of 2–5 catalog parts, for every write pattern. | Any disagreement. |
| E41b | Open, no prediction (shaping at scale): an exhaustive search, from the data sheets alone, of all constructs of 3–5 catalog parts for ordered shaping maps (output tick strictly increasing in the input level), giving the count by number of ordered bits and the largest map found. | (Exploratory.) |

## Part C: real quantum hardware (E42)

Written 2026-12-03 and committed **before any job was submitted**.
* **Machines:** IBM Quantum (Open plan), ibm_kingston and ibm_marrakesh, both 156-qubit Heron r2.
* **Error rates when compiled:** median CZ error 0.0019 and 0.0025, readout error 0.011 and 0.016.
* **Script:** `experiments/e42_hardware.py`. One Sampler job per machine, 8,192 shots per circuit.
* **Circuits:** compiled with one fixed physical layout:
  * the plane-17 Hit and class field readouts, with and without the Auxiliary Control (X on the top qubit): 25–34
    CZ gates;
  * the two Hadamard tests: 8 and 21 CZ gates;
  * 16 + 2 basis-state readout calibrations, on the same qubits.
* **Mitigation:** tensored readout mitigation (borrowed method), with per-bit flip rates from the basis-state
  calibrations. The Hadamard-test ancilla is corrected by its own two calibrations.

**Noise reasoning (written before the runs).** Under uniform (depolarizing) noise, every outcome moves toward 1/16.
For the plane-17 Hit field, the exact P(8) and P(0) are both exactly 1/16, so uniform noise cannot move them. Only
non-uniform errors (coherent errors, decay toward |0⟩) can. From the compiled gate counts and error rates, the circuit
fidelity is roughly 0.85–0.95, so leakage onto odd frequencies of about (1 − F)/2 ≤ 0.08 is expected.

| ID | Prediction (each must hold on **both** machines) | Fails if |
|----|------------|----------|
| E42a | The class number from hardware: the mitigated Hit-field readout gives P(8) and P(0) both in [0.0352, 0.0977]. So 8·√P(8) rounds to h(−51) = 2, and 8(1 − √P(0)) rounds to the Hit count 6. | Either outside the interval on either machine. |
| E42b | The selection rule on hardware: the mitigated odd-frequency weight of the Hit field is ≤ 0.10 (exact: 0). The class field's is in [0.30, 0.45] (exact: 0.375). | Otherwise. |
| E42c | The Auxiliary Control on hardware: total variation between the mitigated readouts with and without X on the top qubit is ≤ 0.05, for both fields. | Either > 0.05. |
| E42d | Hadamard tests on hardware (ancilla readout-corrected): P(0) ≥ 0.90 for the Hit field (exact 1), in [0.55, 0.70] for the class field (exact 0.625), and a gap ≥ 0.25 between them. | Otherwise. |
| E42e | Open, no prediction: total variation of every readout from the exact answer, raw and mitigated, and whether the odd-frequency leakage tracks it on real hardware (the E40b noise gauge). | (Exploratory.) |

## Part D: more real hardware (E43)

Written 2026-12-03 and committed **before any Part D job was submitted**. It was written after finding an error in
the first scoring of Part C.
* **The error:** compiler routing can measure a logical bit on a different physical qubit than the calibration
  circuits measured it on. The first E42 scoring corrected bits by index, not by physical qubit.
* **The consequence:** on ibm_marrakesh, the parity bit was measured on qubit 39 (0 → 1 readout flips: 14.8%) but
  corrected with qubit 53's rates.
* **Rescored with the physical mapping:** both machines pass all of E42a–d. See RESULTS_PHASE6.md, section 6, which
  gives both scorings.

All Part D scoring uses the physical mapping. Script: `experiments/e43_hardware.py`. Four jobs (about 200 s of quantum
time in all).

| ID | Run | Prediction | Fails if |
|----|-----|-----------|----------|
| D1 | ibm_marrakesh, the 24 E42 circuits again on the **same** layout (53, 54, 52, 39, 33) | **Reproducibility:** E42a–d all hold again. | Any of E42a–d fails. |
| D2 | ibm_fez, a third machine. The layout is a 5-qubit path whose qubits all have T2 ≥ 100 µs and listed readout error ≤ 0.02. | E42a–d all hold. | Any fails. |
| D3a | ibm_kingston. The plane-17 Hit and class fields at each of the 16 whole-field moves f(t + o), 4,096 shots each. By the shift theorem (E38a) all 16 have the same exact spectrum, but each compiles to a different circuit. | Every one of the 32 moved readouts is within total variation 0.12 of the exact spectrum. The limit is set from E42's 0.05–0.10. | Any > 0.12. |
| D3b | Same job: the **average** of the 16 moves (65,536 shots in all) against the unmoved circuit run once at 65,536 shots. | **Write averaging is an accuracy dial.** The average is closer to exact than the single circuit, for both fields. Reason: different compiled circuits carry different coherent errors, which partly cancel. This is the idea behind randomized compiling (borrowed); here the variants come from the engine's own writes. | The single circuit is as close or closer, for either field. |
| D4a | ibm_kingston. Plane 257 on 8 qubits: the Hit field, which ignores the top qubit (half-turn invariance, E37d), so its oracle acts on 7 qubits; 298 CZ. | **The selection rule's leak predicts the zero line.** Model: uniform noise with fidelity F puts half its weight on odd outcomes, so odd = (1 − F)/2. Read F = 1 − 2·odd from the leak. Then P(0) = F·(84/256)² + (1 − F)/256 to within 0.03. | Off by more than 0.03. |
| D4b | Same job, with vs without X on the top qubit (the Auxiliary Control) | P(0) differs by ≤ 0.02 and the odd weight by ≤ 0.03. Full-distribution total variation is not used: with 256 outcomes and 8,192 shots, sampling alone gives about 0.18. | Otherwise. |
| PS | Every Hit-field readout of Parts C and D | **Symmetry post-selection (borrowed technique, engine-supplied symmetry).** Discarding the odd outcomes, which the engine says are impossible, and renormalising brings every readout closer to the exact spectrum. | Any readout gets farther. |
| D-open | (exploratory) | Is qubit 39's readout fault still there? The class number at 8 qubits, 128·√P(128) (exact 6; uniform noise biases it toward 8). The write-to-write spread on real hardware. | (Exploratory.) |

### Part D addendum (committed before the D2r and D3 jobs; D1, D2 and D4 had already run)

* **D3 shot change.** D3 did not run: IBM's runtime requires one shot count per job. The unmoved circuit "at 65,536
  shots" is now run as 16 copies of the same compiled circuit at 4,096 shots each, pooled. That is statistically the
  same; the D3a and D3b predictions are unchanged.
* **D2r (new).** In D2, ibm_fez qubit 123 read 1 in about 97% of shots with nothing applied to it, while its listed
  readout error was 0.006. D2 is scored as run, and it fails. D2r reruns the same 24 circuits on ibm_fez with qubit
  123 excluded. No strict-limit path avoids it, so the limits are relaxed to T2 ≥ 80 µs and readout ≤ 0.03.
  * **Prediction:** E42a–d all hold.
  * **Fails if:** any of them fails.

### E45: replication of a pattern found in D3 (committed before the E45 job)

The pattern was found after the D3 data were seen; this job tests it on fresh data.
* **What D3 showed:** all 16 moves of each field compile to an identical gate list (same CZ and single-qubit pulse
  counts; only virtual Z angles differ). Yet the moves with o ≡ 3 (mod 4) had a larger error in both fields:
  * one-sided permutation p = 0.0012 (Hit), 0.0016 (class), 0.0007 combined;
  * this pattern was chosen after looking, so those p-values are not confirmatory.
* **A second D3 finding:** a move's distance from the average of all moves, computed without knowing the answer,
  correlated with its true error (r = 0.89 Hit, 0.42 class).
* **The E45 job:** ibm_kingston, the same physical qubits as D3 (57, 67, 68, 69, 70), the 32 moved circuits and 16
  calibrations, 4,096 shots each.

| ID | Prediction | Fails if |
|----|-----------|----------|
| E45a | The o ≡ 3 (mod 4) moves again have a larger mean error than the other 12, in both fields, with combined one-sided permutation p < 0.05. | Otherwise. |
| E45b | Distance to the consensus correlates with true error at r > 0.3, in both fields. | Either r ≤ 0.3. |
