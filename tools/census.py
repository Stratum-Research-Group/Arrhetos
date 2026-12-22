"""Census of the Rhin-Viola family over a box of tuples.

Box: every one of the sixteen integers (2.7)+(4.7) in [1, B], the two linear
relations, and the (4.7) non-negativity.  Tuples are visited once per Theta
orbit (|Theta| = 16, I is invariant under it).
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arrhetos.fast import measure_fast

ROT = [[(k + i) % 8 for i in range(8)] for k in range(8)]
SIG = [2, 1, 0, 7, 6, 5, 4, 3]
IDX = [r for k in range(8) for r in (ROT[k], [SIG[i] for i in ROT[k]])]


def theta_images(t):
    return [tuple(t[i] for i in idx) for idx in IDX]


def canonical(t):
    """Least of the 16 Theta images.  A lexicographically least rotation has to
    start at a minimum element, so only those candidates are built."""
    m = min(t)
    best = None
    for idx in IDX:
        if t[idx[0]] != m:
            continue
        c = tuple(t[i] for i in idx)
        if best is None or c < best:
            best = c
    return best


def primed(t):
    h, j, k, l, m, q, r, s = t
    return (h + l - j, j + m - k, k + q - l, l + r - m,
            m + s - q, q + h - r, r + j - s, s + k - h)


def enumerate_box(B, hmin=1, hmax=None):
    """Every valid tuple with all sixteen integers in [1, B].

    The innermost loop over q is replaced by the intersection of the linear
    constraints, which is what makes a full box 19 pass affordable.
    """
    for h in range(hmin, (hmax or B) + 1):
        for j in range(1, B + 1):
            for k in range(1, B + 1):
                for l in range(1, B + 1):
                    for m in range(1, B + 1):
                        r = h + m - k
                        if r < 1 or r > B:
                            continue
                        if not (1 <= h + l - j <= B):
                            continue
                        if not (1 <= j + m - k <= B):
                            continue
                        if not (1 <= l + r - m <= B):
                            continue
                        if not (1 <= m + j - l <= B):
                            continue
                        lo = max(1, l - j + 1, l - k + 1, r - h + 1, r + l - B,
                                 1 + l + h - j - k)
                        hi = min(B, B + l - j, B + l - k, B + r - h, r + l - 1,
                                 B + l + h - j - k)
                        for q in range(lo, hi + 1):
                            s2 = j + q - l
                            t = (h, j, k, l, m, q, r, s2)
                            if t[0] != min(t):
                                continue
                            if canonical(t) != t:
                                continue
                            yield t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--box", type=int, default=19)
    ap.add_argument("--keep", type=int, default=25)
    ap.add_argument("--out", default=None)
    ap.add_argument("--hmin", type=int, default=1)
    ap.add_argument("--hmax", type=int, default=None)
    args = ap.parse_args()
    B = args.box
    t0 = time.time()
    seen = 0
    visited = 0
    failed = 0
    valid = 0
    best = []
    hist = {}
    seen_mu = set()   # keep the best tuple per DISTINCT mu value: Phi-images all
                      # share a mu exactly, and without this a single orbit can
                      # fill the keep-list and hide every other value
    for t in enumerate_box(B, args.hmin, args.hmax):
        seen += 1
        visited += 1
        r = measure_fast(t)
        if r is None:
            failed += 1
            continue
        c0, c1, M, N, Q, iE, iE2, c2, mu = r
        if not (c0 > c2) or mu != mu or mu == float("inf"):
            continue
        valid += 1
        b = round(mu, 3)
        hist[b] = hist.get(b, 0) + 1
        key = round(mu, 11)
        if key in seen_mu:
            continue
        seen_mu.add(key)
        if len(best) < args.keep or mu < best[-1][0]:
            best.append((mu, t, c0, c1, c2, M, N, Q, iE, iE2))
            best.sort(key=lambda z: z[0])
            del best[args.keep:]
        if visited % 50000 == 0:
            print("  visited %d  valid %d  best %.9f  %.0fs"
                  % (visited, valid, best[0][0], time.time() - t0), flush=True)
    out = {
        "box": B,
        "tuples_in_box": seen,
        "theta_canonical_visited": visited,
        "stationary_point_failures": failed,
        "valid_c0_gt_c2": valid,
        "seconds": round(time.time() - t0, 1),
        "best": [{"mu": b[0], "tuple": b[1], "c0": b[2], "c1": b[3], "c2": b[4],
                  "M": b[5], "N": b[6], "Q": b[7], "int_E": b[8], "int_E2": b[9]}
                 for b in best],
        "mu_histogram_1e3": {str(k): v for k, v in sorted(hist.items())},
    }
    path = args.out or "out/census_B%d.json" % B
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "mu_histogram_1e3"}, indent=1))


if __name__ == "__main__":
    main()
