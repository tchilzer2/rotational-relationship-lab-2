# Phase 4 results: nodes, nodes of nodes, and nodes within nodes

Predictions: [PREDICTIONS_PHASE4.md](PREDICTIONS_PHASE4.md), committed before each part ran (Part 1: commit
`e7c25f8`; Part 2: commit `448fa3a`; Part 3: commit `7fcc262`). Records: `results/E24_persistence.json`,
`results/E25_E27_coupling.json`, `results/E26_node_noise.json`, `results/E28_E29_staggers.json`,
`results/E28b_inner_without_7.json`, `results/E29_ledger.jsonl`, `results/E30_inner_without_7_full.json`. Module: `lab/nodes.py`.
Self-checks: `tests/test_nodes.py`. Charts: `charts/p4_*.png`.

**Score: 23 of 23 predictions passed** (19 in Parts 1–2, 4 in Part 3, E30, added in v1.3.1). One script bug was found and fixed during the run (E24e, below). The node
data are the certified nodes of the earlier research (full-reptend-node-constraints, DOI 10.5281/zenodo.24639104),
copied to `data/node_certificates/`. `lab/nodes.py` reproduces every one of them exactly before any experiment uses
them: the nine nodes (three 11-plane cores, three 14-plane extensions, three 7-plane builds) with their ticks and
class words, and the three recorded coupled clocks with their periods and ticks.

Labels used below. **Proved** means there is a proof here, and the computation confirms it. **Measured** means exact
computation over a stated range, with no proof. **Exploratory** means there was no prediction. "New" means it is not in the earlier
lab phases or the node manuscript; no literature search has been made, so it is not a claim of priority.

---

## 1. The coupling law: two-state nodes stay two-state when coupled, at every level (new; proved; E25, E27)

Read a two-state node as one clock (a *superplane*) of period T with its two admissible ticks, a and a + T/2. Couple
two such nodes A and B at relative offset k. A tick of A and a tick of B meet at exactly one tick of the joint period
when they agree mod g = gcd(T_A, T_B), and never otherwise. Half a period is either 0 or g/2 mod g, depending only on
the powers of 2 in T_A and T_B. Counting the meetings gives:

> **Two two-state nodes coupled at any offset give exactly 0 or 2 states. Exactly 2 of the g relative offsets give 2,
> namely k = b − a and k = b − a + g/2.** The coupled construct is again a two-state node, so the law repeats at
> every level. Nodes of nodes, and nodes of nodes of nodes, are always two-state or empty, never anything else.

Checked:
* All 81 ordered pairs of the nine nodes (each node also with itself): the landscape is exactly {2 at the two
  predicted offsets, 0 everywhere else}. Actual couplings at the working offsets and at random others agree. (E25a)
* All 12,096 offsets of the 7-plane node pairs, against an independent count on the plain union of their planes. (E25b)
* The three recorded three-node clocks, exhaustively over every relevant offset class: 120,960 × 4,860 classes for
  the cores, 483,840 × 855,360 for the extensions, 6,048 × 4,032 for the 7-plane builds. In every case exactly 2 values
  of the second offset work, and for each of those exactly 2 of the third. The working share is (2/g₁)(2/g₂) exactly,
  for example 6.80 × 10⁻⁹ for the cores. (E27a)
* The recorded offsets 52,040 / 1,835 / 312,875 / 632 are in the working sets the formula gives. (E27c)
* **Clocks of clocks.** The three recorded clocks (33, 42 and 21 planes) coupled pairwise and all together follow the
  same law. All three together make a **96-plane two-state construct**, period 1,019,315,404,800, at offsets
  (0, 2,209,939,200, 87,696), with ticks 158,901,509,537 and 668,559,211,937, exactly half a period apart. (E27d)

What this means for the research: you never have to search for a two-state coupling. The two working offsets are
given by a formula from the nodes' own ticks. Building larger two-state machines out of smaller ones is exact and
costs nothing extra.

**Lifted flatness and silence (proved, E25c, E25d).** The plane laws carry over to whole nodes:
* A node pair's coupling landscape is flat exactly when gcd(T_A/2, T_B/2) = 1. None of the nine nodes are
  "always compatible" (g = 2) with each other.
* A node's state sign (+1 at one state, −1 at the other) is silent against another node's state sign when their v2
  differ (66 of 81 pairs). It is silent against another node's indicator whenever v2(T_A) ≥ v2(T_B) (48 of 81). This
  is the same rule as the plane-level probes of Phase 2.

**Node-level flip law (proved, E27b).** Between the two states of a coupled clock, only the nodes with the largest
power of 2 in their period change their class word, and inside them only the planes with v2(m) = v2(T_total). In the
core clock that is one plane of the 17-core (v2 = 8, against 7 and 2). In the 7-plane clock it is three planes, in the
two nodes with v2 = 6.

## 2. Noise through nodes reads out class numbers (new at node scale; proved + measured; E26)

This is the recovered direction: noise through in-step planes pulls out deep properties of the primes.

* **A node's even/odd imbalance is a class-number sum.** Let K(t) be the number of planes Hitting at tick t. Then
  (sum of K over even ticks) − (sum over odd ticks) = Σ over the node's planes with p ≡ 1 (mod 4) of
  (T/m)·(−(3/p))·h(−3p). This is exact for all eight nodes small enough to run densely. Examples:
  * 7core: 38,544, from h(−3p) = 12, 2, 6, 8, 4, 30, 48, 12 for p = 109, 17, 29, 61, 97, 3137, 7057, 1153.
  * 17core: 281,070.
  * 23core: −161,700.
  * 7extended: 2,207,556, which includes p = 2,483,713 with h(−3p) = 584. (E26c)

  Proof: the parity of a tick is the parity of its position in each even period, so the node imbalance is a weighted
  sum of the plane imbalances. Phase 3 (E18) showed each plane imbalance is −(3/p) h(−3p).
* **E18 holds further out.** The plane identity holds for all 40 primes in the node pool, up to 2,483,713. That is
  25 times past the range where it was found and tested (10⁵). (E26c)
* **Node noise is built from plane-pair noise.** The node-to-node digit-noise probe equals the weighted sum of its
  plane-pair probes at every lag tested, for all 21 node pairs (exact integers). Pairs of planes with different v2
  contribute exactly zero. (E26a, E26b)
* **Whole nodes can be silent to each other.** When two nodes share no v2 value between their planes, the whole
  node-to-node probe is zero at every lag. This happens for 17core_7 (v2 values 4, 5, 6) against 23core (v2 values 1, 2).
  Every other pair speaks.

## 3. Where nodes fall short of independence (new; measured; E26d)

This bears on an open question of the node manuscript: why joint counts sit far below the independence estimate.
Counting exactly how many planes Hit at each tick (K = 0 … all) shows the shortfall is **not spread out**.

![K shortfall](charts/p4_K_shortfall.png)

* At every level up to the last few, the counts match independent planes to within about 7% (ratios 0.95 to 1.07).
* The shortfall begins at K = 7 of 11 for the 7-core, K = 9 for the 17-core, and K = 10 for the 23-core.
* At the full lock the ratio is 0.35, 0.028 and 0.32.

Nodes behave like independent planes until the last hands go in, and the constraint lives entirely in the near-full
lock. The 7-plane and 14-plane nodes show the same shape (`results/E26_node_noise.json`).

## 4. Staggers: stacking hands from three nodes (new; measured; E28a)

The 33 planes of the core clock (three 11-plane nodes at their recorded offsets) were added one hand at a time:
* in rotation (7core plane 1, 17core plane 1, 23core plane 1, 7core plane 2, …);
* in block order (all of 7core, then 17core, then 23core);
* in 100 random orders.

![Staggers](charts/p4_staggers.png)

* Every prefix with N > 0 obeyed Theorem 2, and every order ended at the recorded clock's two ticks. (E28a)
* **The lock closes for good at hand 28 in both rotation and block order**, after a different path. Rotation opens
  wide first (up to 1,008 states at hand 6) and then narrows. Block order stays near two states, reopens when the
  23-core's planes start going in (up to 56 states), and closes again. In the 100 random orders the lock closes for
  good between hand 18 and hand 33 (median 28).
* **A lock can reopen when a hand goes in.** N counts ticks over the current joint period. When a new plane brings a
  new prime factor into the period, the period grows, and the count can rise. Examples: 7core is already two-state
  after 8 of its planes (T = 30,240). Adding plane 3137 gives 6 states, and adding 7057 closes it again.
* **Block order:** once the 7-core is locked, all eleven of the 17-core's planes go in one at a time without the count
  ever leaving 2.

## 5. Nodes within nodes (new; measured; E28b, E28c)

Inside the 33-plane core clock (at its own dials) there are **inner nodes**: two-state sub-rosters made of planes from
different nodes.
* **With plane 7** (which is two-state by itself): the smallest inner node has 3 planes, 7 and 97 from the 7-core
  plus 17 from the 17-core, period 96, ticks 17 and 65. The exhaustive search over planes below 2,000 found 2, 7 and
  35 two-state sub-rosters of 3, 4 and 5 planes. 39 inner nodes with fewer than 11 planes mix two or more nodes.
* **Without plane 7** (`experiments/e28b_inner_without_7.py`, `results/E28b_inner_without_7.json`, exhaustive over
  the 23 candidate planes below 2,000): no inner node has 2, 3 or 4 planes. **The smallest have 5
  planes, and all 10 of them mix planes from two different nodes.** Examples:
  * 19, 109, 61 (7-core) + 181, 1621 (23-core), period 1,620;
  * 19, 109, 17 (7-core) + 433, 1297 (17-core), period 1,296.

  This agrees with the earlier minimal-node result (4 planes is the smallest two-state node found anywhere without 7).
  Inside a coupled clock, the smallest come out at 5. (Section 5b confirms these counts with an uncapped search and
  extends it to 6 planes. It also shows the 10 rosters are 6 distinct sets of primes, because plane 17 is in two nodes.)
* **Greedy removal** from the full clock (200 random orders) gave 200 different minimal two-state sub-rosters, from
  which no single plane can be removed, with 13 to 18 planes. All 25 described in the results file (the smallest)
  use planes from all three nodes. The other 175 were recorded by size only.

**Nesting law (new; proved; E28c).** When a two-state roster sits inside a larger two-state roster, the larger one's
two states land on both inner states exactly when the two periods have the same power of 2. When the outer period
has more factors of 2, both outer states land on the same inner state. This held on all 96 inner/outer pairs found (42
land on both, 54 on one). The longest nesting chain found is 4 levels deep.

This is the "hands" picture made exact. An inner node's two states either continue into the outer node's two states
(in step) or both outer states sit on top of one inner state (out of step). It is the same 2-adic rule that decides
silence and coupling.

## 5b. The complete search to 6 planes, without plane 7 (Part 3; measured; E30)

`experiments/e30_inner_without_7_full.py`, `results/E30_inner_without_7_full.json`, run log
`results/E30_run_log.txt`. Predictions E30a–e were committed before the run (commit `7fcc262`).

**Why it was rerun.** E28b's merge dropped any roster whose intermediate state list passed 200,000, without recording
the drop. A test of the new search found intermediate lists of 808,142 states already at 3 planes, so E28b's counts
needed an independent check. E30 has no cap. It sorts the 23 candidate planes by period and walks every subset as a
prefix tree, so each roster's ticks come from its parent's ticks by one exact CRT merge. It visited all 145,498
rosters of 1 to 6 planes; the largest intermediate list had 2,302,720 states. Running time 11 minutes, in the
background (the earlier 15-minute limit was a self-imposed run cap, not a barrier).

| ID | Prediction | Result |
|----|------------|--------|
| E30a | Same counts as E28b at 2–5 planes (0, 0, 0, 10) | **PASS.** Identical, roster for roster. The cap did not hide any inner node. |
| E30b | 6-plane inner nodes exist | **PASS.** 94 two-state rosters of 6 planes. |
| E30c | Every one uses planes from at least two nodes | **PASS.** All 10 five-plane and all 94 six-plane rosters mix nodes; 2 and 35 of them use all three. |
| E30d | Nesting law for 5-inside-6 | **PASS.** 54 of 54 pairs: 42 with equal v2 land on both inner states, 12 with larger outer v2 land on one. |
| E30e | (exploratory) new minimal 6-plane inner nodes | 47 of the 94 contain no 5-plane inner node: new building blocks. |

**Plane 17 is in two nodes, and its two copies have the same Hits.** Plane 17 belongs to both the 7-core and the
17-core. At the clock's offsets its two copies sit 52,040 ticks apart, which is 8 mod 16: exactly half of 17's
period. Hits are unchanged by a half-turn (only h = 3 has this property, Phase 1). So the two copies have identical
Hit sets, and any roster can use either copy with the same ticks. The class bit flips under a half-turn, so the two
copies carry **opposite class signs at every tick**. Counted as sets of primes, the inner nodes are:

| planes | rosters | distinct prime sets | minimal prime sets |
|---|---|---|---|
| 5 | 10 | 6 | 6 |
| 6 | 94 | 60 | 32 |

Four 6-plane rosters hold both copies of 17; each is a 5-plane inner node with its 17 doubled.

**What the 6-plane inner nodes look like.**
* Periods run from 1,296 to 20,736, small enough to check every tick directly. They are the smallest two-state parts
  in the whole construct, and the natural parts for small, fully checkable engines.
* v2 of the period: 4 or 5 in 68 of 94, 6 in 11, 2 in 9, and 8 in 6. All the v2 = 8 ones contain 193 and 257, whose
  periods carry 2^6 and 2^8.
* Most-used planes: 19 (in 75 of 94), 109 (64) and 97 (47) from the 7-core, then 1297 from the 17-core and 181 from
  the 23-core. The 7-core supplies most of every inner node, and the other nodes supply the rest.
* The smallest-period minimal ones: 17, 19, 97, 109 (7-core) + 193, 433 (17-core), period 1,728; and
  17, 19, 61, 109 (7-core) + 433 (17-core) + 181 (23-core), period 2,160, which uses all three nodes.

## 6. Persistence of known laws at node scale (E24)

| Law | Where checked | Result |
|---|---|---|
| Theorem 2 (partner t + T/2, flip set = planes with v2(m) = v2(T)) | 9 nodes, 84 single-removal sub-rosters, 3 clocks, all stagger prefixes, all inner nodes | holds everywhere (E24a, E28a) |
| Dial-mean = independence estimate; reduction = CRT count | all 9 nodes (reduction where S ≤ 5·10⁷: 8 of 9) | exact (E24b) |
| Flat ⇔ gcd(m_p/2, m_q/2) = 1 | all 780 pairs of the 40 pool primes, up to 2,483,713 (92 flat) | holds, including pairs past Phase 3's 10⁶ range (E24c) |
| N = 2 sits at or below the dial-mean | all 9 nodes: ratio 0.012 (17-extended) to 0.60 (7core_7) | holds (E24d) |
| Only (7, 19) is a two-state pair at some dial | all 780 pool pairs | holds (E24e) |
| Conjecture 14.3 form (no zero-dial two-state pair/triple without 7) | pool pairs, 3,654 triples of pool primes < 5,000 | holds. Zero-dial two-state triples found: (7, 17, 97), (7, 17, 193), (7, 61, 181), all with 7 (E24e) |
| E18 class-number identity | 40 pool primes up to 2,483,713 | holds (E26c) |

**Script bug, recorded.** The first E24 run tested "two-state at some dial" with the minimum over dials. That is the
same mistake Phase 3 corrected in Phase 1, and it missed (7, 19), whose minimum is 0 while it reaches 2 at relative
dial 1. The test was changed to "reaches 2 at some dial" and re-run. The prediction then passed. Both runs used the
same data; only the test line changed.

## 7. Discovery ledger on node rosters (exploratory; E29)

The ledger tested five statements on 54,708 sub-rosters (3 to 5 planes) of the core clock's planes below 2,000,
split into training and held-out halves:

| ID | Statement | Status |
|---|---|---|
| H1 | N is even | positive (Theorem 2, as expected) |
| H2 | **N = 0 exactly when some pair of the roster has no joint Hit** | **positive: 27,354 / 27,354 training, 27,354 / 27,354 held out** |
| H3 | N = 0 exactly when some pair or triple has no joint Hit | positive (implied by H2) |
| H4 | a two-state roster has an odd-sized flip set | negative (22 of 28) |
| H5 | a two-state roster contains two planes from the same node | positive (28/28, 16/16) |

H2 is the notable one. Within this range, a lock that cannot open at all is always blocked by a single pair of planes.
No triple-level blocking appeared. It is found by the engine, verified on the held-out half, and not proved. It is
limited to small planes and up to 5 planes at the clock's dials.

## What is new, what is borrowed, what is untested

* **New here (proved):**
  * the coupling law and its repetition at every level (nodes of nodes of nodes);
  * the closed form for the working offsets;
  * lifted flatness and silence for nodes;
  * the node-level flip law;
  * the class-number readout of a node's imbalance;
  * the nesting law for nodes within nodes.
* **New here (measured):**
  * where the shortfall from independence sits (the last hands);
  * stagger paths, and locks that reopen;
  * inner nodes mixing two nodes, with 5 planes the minimum without 7, confirmed by an uncapped search, and 94
    six-plane inner nodes, 47 of them new minimal ones (E30);
  * the two copies of plane 17 in the core clock have identical Hits and opposite class signs;
  * pairwise blocking (H2);
  * E18 to 2.48 million;
  * flatness past 10⁶.
* **Borrowed:**
  * Theorem 2 and the node constructions (the earlier node research);
  * Midy's half-turn;
  * the class-number formula behind E18 (Girstmair's digit-sum results, used in Phase 2);
  * the generalized CRT.
* **Untested / open:**
  * a proof of H2;
  * whether the reopen/close pattern of staggers has a rule;
  * inner nodes of 7+ planes without 7 (the 6-plane search took 11 minutes; 7 planes is about 2.5 times as many rosters);
  * nodes of different bases;
  * whether the class-number readout of a node can be inverted to recover individual class numbers.
