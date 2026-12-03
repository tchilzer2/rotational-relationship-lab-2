"""E32f (exploratory, not pre-registered; follows the E32 failures) - direct addressing and the cause of E33a.

Same 2,000 seeded constructs as E32. Mode "direct": every part except the first carrier is written, each by moving
its own offset by h_i = gcd(T_i, lcm of the others)/2. Checks: every write gives N = 2; the write map is linear;
the write matrix is the identity in pattern coordinates (pinned states, then relations to the first carrier); and,
in every mode, whether the parity (class-number) readout changes only in constructs containing the (7,19) pair, the
only part with v2(T) = 1.
Usage: python experiments/e32f_direct_addressing.py [N_CONSTRUCTS=2000] [SEED=31]
"""
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import v2  # noqa
from lab.engine import Construct, all_writes  # noqa
from lab.parts import catalog  # noqa
from lab.record import save  # noqa

t0 = time.time()
NC = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 31
parts = catalog()
rng = random.Random(SEED)
constructs = []
while len(constructs) < NC:  # identical sampling to E32
    k = rng.randint(2, 5)
    constructs.append(rng.sample(parts, k))

res = {"direct": dict(two_state=0, linear=0, identity=0, bijective=0), "parity": {}}
odd_shift_without_pair = 0
for mode in ("sequential", "absolute", "direct"):
    st = dict(changes=0, changes_with_pair=0, changes_without_pair=0, constructs_with_pair=0)
    for ps in constructs:
        n = len(ps)
        cs = {w: Construct(ps, w, mode) for w in all_writes(n - 1)}
        has_pair = any(p.name == "pair_7_19" for p in ps)
        st["constructs_with_pair"] += has_pair
        changed = len({c.parity_readout() for c in cs.values()}) > 1
        st["changes"] += changed
        st["changes_with_pair"] += changed and has_pair
        st["changes_without_pair"] += changed and not has_pair
        z = tuple([0] * (n - 1))
        odd = any((cs[w].offsets[i] - cs[z].offsets[i]) % 2 for w in cs for i in range(n))
        if mode == "direct":
            odd_shift_without_pair += odd and not has_pair
            r = res["direct"]
            ok2 = all(c.N == 2 for c in cs.values())
            r["two_state"] += ok2
            if not ok2:
                continue
            pz = cs[z].pattern()
            units = [tuple(int(k == i) for k in range(n - 1)) for i in range(n - 1)]
            eff = [tuple(a ^ b for a, b in zip(cs[u].pattern(), pz)) for u in units]
            lin = all(cs[w].pattern() == tuple(zz ^ (sum(b * e[k] for b, e in zip(w, eff)) % 2) for k, zz in enumerate(pz))
                      for w in cs)
            r["linear"] += lin
            r["bijective"] += len({c.pattern() for c in cs.values()}) == 2 ** (n - 1)
            # identity: written part i (in order) flips exactly its own coordinate
            c0 = cs[z]
            pin, car = c0.pinned, c0.carriers
            coord = lambda i: pin.index(i) if i in pin else len(pin) + car.index(i) - 1
            r["identity"] += all(eff[k] == tuple(int(j == coord(i)) for j in range(n - 1))
                                 for k, i in enumerate(c0.written))
    res["parity"][mode] = st
    print(mode, st, flush=True)
print("direct", res["direct"], "odd shifts without the pair:", odd_shift_without_pair)
save("E32f_direct_addressing", __file__, dict(parameters=dict(constructs=NC, seed=SEED), **res,
                                              odd_shift_without_pair_direct=odd_shift_without_pair,
                                              verdicts={"exploratory": "not pre-registered; follows E32b/E32c/E33a"}), t0)
