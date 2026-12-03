# Phase 5 draft: toward a directed state engine

Draft written 2026-12-03 while E30 ran. Nothing here is a scored prediction yet. The patterns in section 1 were
found today by exact computation on the recorded constructs (scripts in section 5); Phase 5 turns them into
predictions on constructs they were not found on, and tests them there.

## 1. Patterns found today (exact, on the recorded constructs)

### 1a. Carrier and pinned nodes
In a coupled construct of two-state nodes, its two states are X and X + L/2 (L = lcm of the node periods). A node
of period T_i changes state between them exactly when L/T_i is odd, i.e. when v2(T_i) = v2(L). So:

* the node(s) with the highest v2 **carry** the construct's one free bit (they switch between the two states);
* every other node is **pinned**: it sits in the same state at both ticks.

| construct | carrier (v2) | pinned |
|-----------|--------------|--------|
| three_core (33 planes) | 17core (8) | 7core (7), 23core (2) |
| three_extended (42 planes) | 17extended (14) | 7extended (9), 23extended (6) |
| shared_seven (21 planes) | 17core_7 and 23shared_7, tied (6) | 7core_7 (5) |
| 96-plane level-3 construct | 17extended (14) | the other 8 nodes |

This follows from Theorem 2 and the flip-set law one level up. The new part is reading it as roles: the
v2 ladder decides which node is live and which nodes hold fixed values.

### 1b. Offsets write the pinned values (the write law)
The coupling law gives two working offsets per coupling, k and k + g/2. Shifting node i's offset by
h_i = gcd(T_i, lcm of the other nodes' periods) / 2 moves it to its other working offset.

* **The lock never breaks under writes.** Every one of the 2^n half-shift combinations kept N = 2 exactly:
  8 of 8 for each three-node clock, 512 of 512 for the 96-plane construct.
* **Every pinned pattern is reachable.** The 96-plane construct reached all 256 = 2^8 patterns of its 8 pinned
  nodes. Each three-node clock with one carrier reached all 4 patterns.
* **Writes are linear over GF(2)** (they combine by XOR), with rank n − 1 = the number of pinned nodes.
* **Write matrix (96-plane construct).** Each pinned node is flipped by its own shift. The carrier's shift flips
  the pinned node at the next v2 level down (7extended, v2 = 9). The same happens in three_core (the carrier's
  shift flips 7core, the next level down).
* **Tied carriers form an XOR wire.** In shared_seven, 17core_7 and 23shared_7 switch together. Shifting either
  one flips their relation between "equal" and "opposite", and leaves 7core_7 alone.

As a machine: **an n-node construct is a register with n − 1 writable bits, set by choosing offsets, and one
free bit that the clock itself alternates every half period.** All writes keep it locked at exactly two states.

### 1c. Multi-state rosters are sets of half-turn pairs, not bit registers
Stagger prefixes have N = 2, 6, 24, 48, 144, 1008, 336, ..., 34, 12, 4, 2 (E28a rotation order). These are not
powers of two. A multi-state roster is N/2 half-turn pairs, so the clean bit registers are the two-state
constructs. Two-state constructs are the building blocks.

### 1d. Already established pieces that belong in the engine
* Coupling law (E25a): two-state rosters couple to 0 or 2 states, 2 working offsets out of g, given by formula.
* Lifted silence (E25): the state-sign probe between two nodes is silent when their v2 differ. Signals pass
  only between nodes on the same v2 level, so the v2 levels act as channels.
* Class-number readout (E26c): noise through a node reads Σ (T/m_i)·(−(3/p_i))·h(−3p_i) over its p ≡ 1 mod 4
  planes. Noise through in-step planes pulls out deep properties of the primes.
* Nesting law (E28c): an inner node's states are seen from outside as both states (same v2) or one (lower v2).
  That is the carrier/pinned rule at the inner-node scale.
* Inner nodes (E28b, E30): two-state rosters of 5–6 planes mixing planes from different nodes. Small parts
  with periods small enough to check by brute force.

## 2. The engine, assembled from these parts

1. **Input.** Statistics shaping an LLM answer, e.g. a probability vector over the top tokens, are turned into bits.
2. **Write.** Each bit chooses one of the two working offsets of one node: the half-shift write.
3. **Lock.** The construct stays at exactly two states for every input (proved for pairs, measured for 512/512).
4. **Run.** The clock alternates the carrier bit every half period. The pinned pattern holds the input.
5. **Read.** The class words at the two ticks: the carrier's flip set shows the free bit. Each pinned node's
   flip-set signs show its written bit.
6. **Sift.** Noise through the same-v2 levels reads class-number sums of the member primes. The input decides
   which nodes, and therefore which primes, sit on which level.

Step 6 is the open, central question for Phase 5: **does what gets written change what the noise reads out?**

## 3. Candidate Phase 5 predictions (to be finalized and committed before any run)

| ID | Prediction | Fails if |
|----|------------|----------|
| P5a | Carrier law: in every two-state construct of two-state nodes, a node switches between the two states iff its v2 equals the construct's v2. Tested on constructs not used above: coupled E30 inner nodes, random couplings of the 7-plane builds. | A node switching with lower v2, or a top-v2 node pinned. |
| P5b | Write law: all 2^n half-shift combinations keep N = 2; the pinned pattern is a GF(2)-linear function of the shift bits, of rank n − 1 when the carrier is unique. | Any N ≠ 2, nonlinearity, or lower rank. |
| P5c | Write matrix rule: shifting a pinned node flips only itself; shifting the carrier flips exactly the pinned nodes whose v2 equals v2(g_carrier). (Proof to be attempted first.) | Any other entry. |
| P5d | Tied carriers: when k nodes tie at top v2, they switch together, and shifts set the k − 1 XOR relations among them. | Otherwise. |
| P5e | Readout: the class words at the two states differ exactly on the carriers' flip sets (planes with v2(m) = v2(L)). | Any other plane differs. |
| P5f | Open, the central one: does the written pattern change the construct's noise readout (the class-number sum and the probe values)? If the readout depends on the write, the engine sifts input through arithmetic; if not, the readout is a fixed fingerprint of the roster. | (Exploratory.) |
| P5h | Auxiliary Control isolation: driving the carrier (choosing the read phase) leaves every pinned node's readout unchanged, and the input-noise readout on the pinned levels is identical with and without the control running. | Any leakage of the control into a pinned level. |
| P5i | Open: do token probabilities, entropy and logit gaps produce three different readouts beyond the Auxiliary Control baseline, or does the engine collapse them to the same information? | (Exploratory.) |
| P5g | Open: a working end-to-end toy. Bits from a real LLM's output statistics go in through writes, and the read and sift outputs come back, using small inner-node constructs that can be fully brute-force checked. | (Exploratory.) |

## 4. Decisions (Thomas, 2026-12-03)
* **Inputs: all three statistics.** Token probabilities, entropy and logit gaps each go in as noise, as
  separate runs on the same construct. Entropy and logit gaps are both computed from the probabilities, so this
  also tests whether the engine reads three kinds of information or the same information three times.
* **The free (carrier) bit is an Auxiliary Control** (Thomas's idea, 2026-12-03, in answer to Claude's question
  of what the free bit should stand for): a separately controlled source of noise, run beside every test where an
  input statistic goes in as noise. Claude's part: the question, and the reasons below for why it fits the engine:
  * Lifted silence keeps the control off the written data. The carrier sits alone on the top v2 level, so the
    pinned nodes, which hold the written input, cannot hear it.
  * It gives a matched baseline: the same construct and the same write, driven by known control noise in place
    of the LLM statistic. Any readout the LLM input produces beyond that baseline is what got sifted.
  * Differential reading: reading the same written construct at tick X and at X + L/2 differs only in the
    carrier. Subtracting the two cancels everything the input wrote and leaves the control channel alone.
  * Control comes from choosing the phase (which of the two ticks is read, or a pattern of them), not from a
    write. Writes cannot move the carrier, so the control stays independent of the input.
  * Several constructs side by side give one Auxiliary Control bit each.
* **Encoding into writes:** Gray code, so neighbouring input values differ by one write. Writes combine by XOR,
  so a small change in the statistic becomes a small change in the pinned pattern.
* **Source of the statistics:** start with a local model on this PC (the CAMI Ollama/Qwen setup), so nothing
  leaves the machine. Whether its API gives per-token probabilities is to be checked first.

## 5. Scripts behind section 1
`experiments/p5_write_law_explore.py` (exploratory, not scored) reproduces every number in section 1: the three
three-node clocks with all 8 shift combinations each, and the 96-plane construct with all 512. Scored Phase 5
experiments will get their own scripts once the predictions are committed.
