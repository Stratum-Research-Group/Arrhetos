"""Independent verifier for an Arrhetos certificate.

Imports nothing from the searcher: its own Decimal log/exp, its own digamma
difference (Euler-Maclaurin on the trigamma series, no Bernoulli numbers), its
own Newton, its own interval construction.  Reports pass or fail per field.
"""
import json
import math
import sys
from decimal import Decimal as D, getcontext
from fractions import Fraction as Fr

getcontext().prec = 60

TOL_PT = D("1e-18")      # stationary point agreement
TOL_RES = D("1e-25")     # gradient residual
TOL_VAL = D("1e-10")     # value agreement


def digamma_diff(a, b, N=600):
    """psi(b)-psi(a) = sum_k [1/(a+k) - 1/(b+k)], tail by Euler-Maclaurin."""
    a = D(a.numerator) / D(a.denominator) if isinstance(a, Fr) else D(a)
    b = D(b.numerator) / D(b.denominator) if isinstance(b, Fr) else D(b)
    tot = D(0)
    for k in range(N):
        tot += 1 / (a + k) - 1 / (b + k)
    A, B = a + N, b + N
    tot += ((b + N) / (a + N)).ln()                   # int_N^infty f
    tot += (b - a) / (A * B) / 2                      # f(N)/2
    tot -= (-1 / (A * A) + 1 / (B * B)) / 12          # -f'(N)/12
    tot += (-6 / A ** 4 + 6 / B ** 4) / 720           # +f'''(N)/720
    return tot


def fval(t, x, y, z):
    """signed f, built as a product of powers in Decimal."""
    h, j, k, l, m, q, r, s = t
    n = q + h - r
    num = ((x, h), (1 - x, l), (y, k), (1 - y, s), (z, j), (1 - z, q))
    val = D(1)
    sign = 1
    for (base, e) in num:
        if base < 0:
            if e % 2:
                sign = -sign
            base = -base
        val *= base ** e
    d = 1 - (1 - x * y) * z
    if d < 0:
        if n % 2:
            sign = -sign
        d = -d
    val /= d ** n
    return sign, val


def grad(t, x, y, z):
    h, j, k, l, m, q, r, s = t
    n = q + h - r
    d = 1 - (1 - x * y) * z
    return (h / x - l / (1 - x) - n * y * z / d,
            k / y - s / (1 - y) - n * x * z / d,
            j / z - q / (1 - z) + n * (1 - x * y) / d)


def solve3(a, b):
    m = [list(a[i]) + [b[i]] for i in range(3)]
    for c in range(3):
        p = max(range(c, 3), key=lambda i: abs(m[i][c]))
        if m[p][c] == 0:
            return None
        m[c], m[p] = m[p], m[c]
        for i in range(3):
            if i != c:
                f = m[i][c] / m[c][c]
                for k in range(c, 4):
                    m[i][k] -= f * m[c][k]
    return [m[i][3] / m[i][i] for i in range(3)]


def newton(t, x, y, z, iters=120, negative=False, lo=D(-1e4)):
    for _ in range(iters):
        g = grad(t, x, y, z)
        if max(abs(v) for v in g) < D("1e-50"):
            return x, y, z
        n = D(t[5] + t[0] - t[6])
        h, j, k, l, m, q, r, s = t
        d = 1 - (1 - x * y) * z
        ddx, ddy, ddz = y * z, x * z, -(1 - x * y)
        d2 = d * d
        a = [[-h / (x * x) - l / ((1 - x) ** 2) + n * y * z * ddx / d2,
              -n * z / d + n * y * z * ddy / d2,
              -n * y / d + n * y * z * ddz / d2],
             [-n * z / d + n * x * z * ddx / d2,
              -k / (y * y) - s / ((1 - y) ** 2) + n * x * z * ddy / d2,
              -n * x / d + n * x * z * ddz / d2],
             [-n * y / d - n * (1 - x * y) * ddx / d2,
              -n * x / d - n * (1 - x * y) * ddy / d2,
              -j / (z * z) - q / ((1 - z) ** 2) - n * (1 - x * y) * ddz / d2]]
        st = solve3(a, [-g[0], -g[1], -g[2]])
        if st is None:
            return None
        f0 = max(abs(v) for v in g)
        lam = D(1)
        for _ in range(10):
            nx, ny, nz = x + lam * st[0], y + lam * st[1], z + lam * st[2]
            if negative and not (lo < nx < 0 and lo < ny < 0 and lo < nz < 0):
                lam /= 2
                continue
            if max(abs(v) for v in grad(t, nx, ny, nz)) < f0 or lam < D("0.02"):
                break
            lam /= 2
        x, y, z = nx, ny, nz
    g = grad(t, x, y, z)
    if max(abs(v) for v in g) > D("1e-30"):
        return None
    return x, y, z


def cells_for(vals):
    pts = {Fr(0), Fr(1)}
    for v in set(vals):
        for k in range(1, v + 1):
            pts.add(Fr(k, v))
    pts = sorted(pts)
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]


def union_from(cert, pair):
    sv = cert["symbol_values"]
    vals = [sv[k] for k in sv]
    cells = cells_for(vals)
    hits = []
    for (a, b) in cells:
        w = (a + b) / 2
        hit = False
        for q in cert["quotients"]:
            if not pair:
                if (sum(int(sv[s] * w) for s in q["den"])
                        < sum(int(sv[s] * w) for s in q["num"])):
                    hit = True
                    break
            else:
                for (b1, a1, b2, a2) in q["pairings"]:
                    if (sum(int(sv[s] * w) for s in b1) < sum(int(sv[s] * w) for s in a1)
                            and sum(int(sv[s] * w) for s in b2) < sum(int(sv[s] * w) for s in a2)):
                        hit = True
                        break
            if hit:
                break
        hits.append(hit)
    out = []
    for (cell, h) in zip(cells, hits):
        if not h:
            continue
        if out and out[-1][1] == cell[0]:
            out[-1] = (out[-1][0], cell[1])
        else:
            out.append((cell[0], cell[1]))
    return out


def main(path):
    cert = json.load(open(path))
    t = tuple(cert["tuple"])
    h, j, k, l, m, q, r, s = t
    res = []

    def check(name, ok, detail=""):
        res.append((name, bool(ok), detail))

    primed = (h + l - j, j + m - k, k + q - l, l + r - m,
              m + s - q, q + h - r, r + j - s, s + k - h)
    check("relations h+m=k+r, j+q=l+s", h + m == k + r and j + q == l + s,
          "%d+%d vs %d+%d ; %d+%d vs %d+%d" % (h, m, k, r, j, q, l, s))
    check("all sixteen integers strictly positive",
          min(t + primed) >= 1, str(min(t + primed)))
    check("primed (4.7) values", list(primed) == cert["primed"], str(primed))
    srt = sorted(t + primed, reverse=True)
    check("M, N, Q", [srt[0], srt[1], srt[2]] == cert["MNQ"], str(srt[:3]))

    x0 = [D(v) for v in cert["stationary"]["inside"]]
    x1 = [D(v) for v in cert["stationary"]["outside"]]
    g0 = max(abs(v) for v in grad(t, *x0))
    g1 = max(abs(v) for v in grad(t, *x1))
    check("gradient residual at (x0,y0,z0)", g0 < TOL_RES, "%.1e" % float(g0))
    check("gradient residual at (x1,y1,z1)", g1 < TOL_RES, "%.1e" % float(g1))
    check("(x0,y0,z0) inside the cube", all(0 < v < 1 for v in x0))
    check("(x1,y1,z1) in the exterior region",
          all(v < 0 for v in x1) and x1[0] * x1[1] > 1
          and x1[2] < 1 / (1 - x1[0] * x1[1]))

    # own Newton, own starts: must land on the certified points
    q0 = None
    for st in (("0.37", "0.41", "0.79"), ("0.5", "0.5", "0.5"), ("0.25", "0.35", "0.7")):
        cand = newton(t, *(D(v) for v in st))
        if cand and all(0 < v < 1 for v in cand):
            q0 = cand
            break
    check("independent Newton reaches (x0,y0,z0)",
          q0 is not None and max(abs(q0[i] - x0[i]) for i in range(3)) < TOL_PT,
          "" if q0 is None else "%.1e" % float(max(abs(q0[i] - x0[i]) for i in range(3))))
    q1 = None
    for st in (("-4.5", "-1.3", "-0.8"), ("-3", "-1.8", "-1"), ("-2", "-2", "-2"),
               ("-10", "-0.5", "-0.5"), ("-50", "-0.2", "-0.2"), ("-1.5", "-1.5", "-1"),
               ("-200", "-0.1", "-0.1"), ("-20", "-0.2", "-0.2"), ("-8", "-2", "-1"),
               ("-1000", "-0.2", "-0.2")):
        cand = newton(t, *(D(v) for v in st), negative=True)
        if (cand and all(v < 0 for v in cand) and cand[0] * cand[1] > 1
                and cand[2] < 1 / (1 - cand[0] * cand[1])):
            q1 = cand
            break
    check("independent Newton reaches (x1,y1,z1)",
          q1 is not None and max(abs(q1[i] - x1[i]) for i in range(3)) < TOL_PT,
          "" if q1 is None else "%.1e" % float(max(abs(q1[i] - x1[i]) for i in range(3))))

    s_in, v_in = fval(t, *x0)
    s_out, v_out = fval(t, *x1)
    c0 = -v_in.ln()
    c1 = v_out.ln()
    check("c0 = -log f(x0,y0,z0)", abs(c0 - D(cert["c0"])) < TOL_VAL,
          "%.12f" % float(c0))
    check("c1 = log|f(x1,y1,z1)|", abs(c1 - D(cert["c1"])) < TOL_VAL,
          "%.12f" % float(c1))

    ivE = union_from(cert, False)
    ivE2 = union_from(cert, True)
    check("Omega_E interval set", [[str(a), str(b)] for a, b in ivE] == cert["intervals_E"],
          "%d intervals" % len(ivE))
    check("Omega'_E interval set", [[str(a), str(b)] for a, b in ivE2] == cert["intervals_E2"],
          "%d intervals" % len(ivE2))

    iE = sum(digamma_diff(a, b) for (a, b) in ivE)
    iE2 = sum(digamma_diff(a, b) for (a, b) in ivE2)
    check("int_OmegaE dpsi", abs(iE - D(cert["int_E"])) < TOL_VAL, "%.12f" % float(iE))
    check("int_Omega'E dpsi", abs(iE2 - D(cert["int_E2"])) < TOL_VAL, "%.12f" % float(iE2))

    M, N, Q = cert["MNQ"]
    c2 = D(M + N + Q) - iE - iE2
    check("c2 = M+N+Q - both integrals", abs(c2 - D(cert["c2"])) < TOL_VAL,
          "%.12f" % float(c2))
    ok = c0 > c2
    check("c0 > c2 (Theorem 5.1 applies)", ok, "c0-c2 = %.12f" % float(c0 - c2))
    if ok and cert.get("mu") is not None:
        mu = (c0 + c1) / (c0 - c2)
        check("mu = (c0+c1)/(c0-c2)", abs(mu - D(cert["mu"])) < TOL_VAL, "%.12f" % float(mu))
        check("mu < 5.513891 (published)", mu < D("5.513891"), "%.12f" % float(mu))

    fails = [r for r in res if not r[1]]
    for (name, ok_, detail) in res:
        print("%-46s %s  %s" % (name, "PASS" if ok_ else "FAIL", detail))
    print("\n%d checks, %d failed" % (len(res), len(fails)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
