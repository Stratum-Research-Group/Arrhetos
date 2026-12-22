"""Write a certificate JSON for one tuple."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arrhetos import group, omega
from arrhetos.analytic import RVTuple
from arrhetos.measure import measure


def build(t8):
    t = RVTuple(*t8)
    m = measure(t)
    if m is None:
        raise SystemExit("no stationary points for %r" % (t8,))
    Q = []
    for (num, den) in m["quotients"]:
        Q.append({
            "num": list(num),
            "den": list(den),
            "pairings": [[list(b1), list(a1), list(b2), list(a2)]
                         for (b1, a1, b2, a2) in omega.symbol_pairings(num, den)],
        })
    sv = omega.symbol_values(t)
    return {
        "tuple": list(t8),
        "primed": list(t.primed()),
        "MNQ": list(m["MNQ"]),
        "stationary": {
            "inside": [str(m["x0"]), str(m["y0"]), str(m["z0"])],
            "outside": [str(m["x1"]), str(m["y1"]), str(m["z1"])],
            "residual_inside": str(m["resid0"]),
            "residual_outside": str(m["resid1"]),
        },
        "symbol_values": sv,
        "quotients": Q,
        "intervals_E": [[str(a), str(b)] for (a, b) in m["intervals_E"]],
        "intervals_E2": [[str(a), str(b)] for (a, b) in m["intervals_E2"]],
        "c0": str(m["c0"]), "c1": str(m["c1"]),
        "int_E": str(m["int_OmegaE"]), "int_E2": str(m["int_OmegaE2"]),
        "c2": str(m["c2"]), "gap": str(m["gap"]),
        "mu": str(m["mu"]) if m["mu"] is not None else None,
        "c0_gt_c2": bool(m["gap"] > 0),
    }


if __name__ == "__main__":
    t8 = tuple(int(x) for x in sys.argv[1].split(","))
    name = sys.argv[2] if len(sys.argv) > 2 else "cert_" + "_".join(map(str, t8))
    c = build(t8)
    os.makedirs("certs", exist_ok=True)
    path = os.path.join("certs", name + ".json")
    with open(path, "w") as fh:
        json.dump(c, fh, indent=1)
    print("wrote", path)
    print("mu =", c["mu"], " c0 =", c["c0"], " c2 =", c["c2"], " c0>c2:", c["c0_gt_c2"])
