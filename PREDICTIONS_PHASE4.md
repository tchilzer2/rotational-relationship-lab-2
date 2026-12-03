# Phase 4 predictions: nodes, coupled nodes, staggers. Written before each part runs

Same rules as before: a failed prediction is reported as a failure, and each part's predictions are committed before
that part's code runs.

Notation. A node is a roster of base-10 full-reptend planes with dials; T = lcm of its periods; N = number of
admissible ticks mod T (every plane Hits). A two-state node has N = 2, with ticks a and a + T/2 (Theorem 2).
Offsets follow the node certificates: a node at offset o, read at clock tick t, is in local tick t + o.
v2(n) is the power of 2 in n. The flip set of a roster is the set of planes with v2(m) = v2(T).

Before writing Part 1, the only thing run was reproducing the certificates with the new `lab/nodes.py`: all nine
nodes (three 11-plane cores, three 14-plane extensions, three 7-plane builds) give their certified ticks and class
words, and the three recorded coupled clocks give their certified periods and ticks (and 0 states at zero offsets).

## Part 1 (records E24, E25, E27). Written 2026-12-03, before any Part 1 experiment ran.

### Derived before the run: the coupling law for two-state nodes

Let A and B be two-state nodes with ticks {a, a + T_A/2} and {b, b + T_B/2}, and g = gcd(T_A, T_B). Couple them
with relative offset k (mod g). By the generalized CRT, a tick of A and a tick of B meet at exactly one tick of the
coupled period when they agree mod g, and never otherwise. Since T_A/g and T_B/g are not both even:
* if v2(T_A) > v2(T_B): T_A/2 = 0 (mod g) and T_B/2 = g/2 (mod g);
* if v2(T_A) = v2(T_B): T_A/2 = T_B/2 = g/2 (mod g).
In both cases the number of meeting pairs is 2 for exactly two values of k (k = b - a and k = b - a + g/2), and 0 for
every other k. So:

**Coupling law (to be tested).** Two two-state nodes coupled at any offset give exactly 0 or 2 states, and exactly 2
of the g relative offsets give 2. The coupled construct is again a two-state node, so the law repeats at every level:
a coupled clock of n two-state nodes is two-state or empty, never anything else. The share of offset vectors that
work is the product of 2/g_j over the coupling steps.

| ID | Prediction | Fails if |
|----|------------|----------|
| E24a | Theorem 2 persists: every node, every coupled clock, and every sub-roster tested in Part 1 with N > 0 has N even, every admissible tick t has partner t + T/2, and the class bits that differ between t and t + T/2 are exactly the flip set. | Any exception. |
| E24b | For every one of the nine nodes, the exact dial-mean (Roster.mean) equals the independence estimate T prod(h_i/m_i), and the reduction N(0) = sum over Z_S equals the CRT count wherever S <= 5e7. | Any mismatch. |
| E24c | Flatness persists inside nodes: for every pair of distinct primes in the node pool (all primes in the nine nodes, 59 or fewer, up to 2,483,713, beyond Phase 3's 10^6 range for pairs involving it), the pair's dial landscape is flat exactly when gcd(m_p/2, m_q/2) = 1. | A counterexample. |
| E24d | Every one of the nine nodes sits at or below its dial-mean at zero dials (N = 2 <= mean). | A node whose mean is below 2. |
| E24e | Pair persistence: among all pairs from the node pool, the only one that reaches N = 2 at some dial is (7, 19). At zero dials, no pair or triple from the pool primes below 5,000 is two-state except rosters containing 7 (Conjecture 14.3 form). | Another two-state pair, or a zero-dial two-state pair/triple without 7. |
| E25a | Coupling law: for every ordered pair of the nine nodes (including a node with itself), the exact landscape over k in Z_g has N(k) in {0, 2}, with exactly two k giving 2, at k = b - a and b - a + g/2. | Any other value or count. |
| E25b | The superplane landscape agrees with brute force on the union roster for every pair of the 7-plane nodes over all k (joint periods up to about 10^6). | Any mismatch. |
| E25c | Lifted flatness: a superplane pair landscape is flat exactly when gcd(T_A/2, T_B/2) = 1 (that is, g = 2). | A counterexample. |
| E25d | Lifted silence: the node state sign (+1 at a, -1 at a + T/2) probed against another node's state sign is zero at every lag when v2(T_A) != v2(T_B), and against another node's indicator whenever v2(T_A) >= v2(T_B). | A nonzero value. |
| E27a | For the three 11-plane cores and the three 14-plane extensions, every coupled triple at every offset vector (o2, o3) in a complete grid over the relevant residues has N in {0, 2}, and the share with N = 2 equals (2/g1)(2/g2) exactly. | Otherwise. |
| E27b | Node-level flip law: in every two-state coupled clock found in E27a, the nodes whose class words differ between the two states are exactly the nodes with v2(T_i) equal to the maximum, and inside them exactly the planes with v2(m) = v2(T_total). For the recorded core clock this means only the 17-core changes (v2 = 8 against 7 and 2). | Otherwise. |
| E27c | The closed form k = b - a or b - a + g/2 reproduces the recorded offsets 52,040, 1,835 and 312,875 as members of the working sets. | Not a member. |
| E27d | Nodes of nodes of nodes: coupling the two recorded three-node clocks (core and extended) with each other, and with the shared-seven clock, again gives only 0 or 2 states, with the predicted share. | Otherwise. |
| E27e | Open, no prediction: how the working offsets are spread, how often a random offset vector for k nodes works, and whether some node pairs are "always compatible" (g = 2). | (Exploratory.) |

## Part 2 (records E26, E28, E29). Written 2026-12-03, after Part 1 ran and before any Part 2 code ran.

Part 1 passed (E24 needed one script fix, recorded in the results). Part 2 brings noise through nodes and staggers.

### Derived before the run

**Node noise decomposes into plane-pair noise.** For node signals that are sums of plane signals, X_A = sum_i x_i, the
node-to-node probe over the joint period L = lcm(T_A, T_B) is
C_AB(k) = sum over i in A, j in B of (L / lcm(m_i, m_j)) C_ij(k mod gcd(m_i, m_j)),
since each plane pair's own probe repeats L / lcm(m_i, m_j) times inside L. With the plane silence theorem, only pairs
with v2(m_i) = v2(m_j) can contribute to the digit-noise probe.

**A node's even/odd imbalance is a class-number sum.** Let K(t) be the number of planes of a node Hitting at tick t.
Every period is even, so the parity of t is the parity of t mod m_i, and each residue of plane i appears T/m_i times.
With E18 (delta(p) = Hits at even ticks minus Hits at odd ticks = 0 for p = 3 mod 4, and -(3/p) h(-3p) for p = 1
mod 4), and zero dials:
sum over even t of K(t) - sum over odd t of K(t) = sum over planes with p = 1 mod 4 of (T/m_i) * (-(3/p_i)) h(-3 p_i).
So noise through a whole node reads out a weighted sum of the class numbers of its member primes.

**Nesting law (nodes within nodes).** Let R' be a two-state roster inside a two-state roster R (same dials), with
periods T' | T. Every admissible tick of R is admissible for R', so R's two states reduce mod T' to R''s states. Since
T/2 = 0 (mod T') when v2(T) > v2(T'), and T/2 = T'/2 (mod T') when v2(T) = v2(T'): **the two outer states land on
both inner states exactly when v2(T) = v2(T'), and both land on the same inner state when v2(T) > v2(T').**

| ID | Prediction | Fails if |
|----|------------|----------|
| E26a | The decomposition holds exactly for the digit-noise probe D (2*digit - 9 summed over the node) at every lag, for every pair of the three 7-plane nodes and the three 11-plane cores (dense signals, T up to about 1.1e7). | Any mismatch. |
| E26b | In those probes, every plane pair with v2(m_i) != v2(m_j) contributes exactly zero. | A nonzero contribution. |
| E26c | The class-number readout holds exactly for every node with T <= 4e7 (the three cores, two of the extensions, the three 7-plane nodes). The E18 identity holds for every p = 1 (mod 4) prime in the node pool, up to 2,483,713, which is 25 times past E18's tested range. | Any mismatch. |
| E26d | Open, no prediction: the exact distribution of K (how many hands are in at each tick) for each node, compared level by level with independent planes. Where does the shortfall begin? (This bears on the open question of why nodes sit far below independence.) | (Exploratory.) |
| E28a | Staggers: the planes of the three cores are added at the recorded clock dials in rotation (7core plane 1, 17core plane 1, 23core plane 1, 7core plane 2, ...), in block order, and in 100 random orders. Every prefix with N > 0 obeys Theorem 2, and every order ends at N = 2 with the recorded clock ticks. | Otherwise. |
| E28b | Inner nodes exist: within the 33-plane coupled core clock at its recorded dials, there are two-state sub-rosters with fewer than 11 planes that use planes from at least two different nodes. | None found by greedy removal (200 random orders) and exhaustive search over subsets of up to 5 planes with p < 2000. |
| E28c | Nesting law: for every pair (inner two-state roster, outer two-state roster containing it) found in E28a and E28b, the outer states land on both inner states exactly when v2(T_outer) = v2(T_inner). | A counterexample. |
| E28d | Open, no prediction: at which hand the rotation stagger first becomes two-state compared with block and random orders; how the inner nodes are made up (how many planes from each node); whether nesting chains run more than three levels deep. | (Exploratory.) |
| E29 | Open, no prediction: the discovery ledger tests node-level statements on the rosters produced in E28 (split into training and held-out halves) and records each as positive / negative / inconclusive. | (Exploratory.) |

## Part 3 (written 2026-12-03, before E30 runs): the complete inner-node search without plane 7

E28b searched sub-rosters of the 33-plane core clock (planes with p < 2000, plane 7 excluded, recorded clock dials)
up to 5 planes. Its merge skipped any roster whose intermediate state list passed 200,000, without recording the
skip. A test of the new uncapped search on sizes 2-3 (whose answer, zero, was already published) showed
intermediate lists of 808,142 states, so E28b's sizes 4-5 may have missed rosters. E30
(`experiments/e30_inner_without_7_full.py`) repeats sizes 2-5 with no cap and extends the search to 6 planes,
run in the background with no time limit.

| ID | Prediction | Fails if |
|----|------------|----------|
| E30a | The uncapped search agrees with E28b at every size it covered: 0 two-state rosters of 2, 3 and 4 planes, 10 of 5 planes. | Any count differs (then E28b's counts are corrected and the cap is named as the cause). |
| E30b | Two-state rosters of 6 planes without plane 7 exist. (Reason: a plane whose Hits contain both ticks of a 5-plane inner node extends it; with 18 other planes and about a 1-in-9 chance each, about 20 are expected from the ten 5-plane nodes alone.) | None. |
| E30c | Every two-state roster found, at every size, uses planes from at least two of the three nodes. | A single-node two-state roster without 7. |
| E30d | Nesting law: for every 6-plane two-state roster containing a 5-plane two-state roster, the outer states land on both inner states exactly when v2(T_outer) = v2(T_inner). | A counterexample. |
| E30e | Open, no prediction: how many 6-plane rosters are new minimal inner nodes (containing no smaller two-state roster), and how they split across the three nodes. | (Exploratory.) |
