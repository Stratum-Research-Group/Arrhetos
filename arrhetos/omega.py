"""The sets Omega_E and Omega'_E of (5.12)-(5.13) and their dpsi-integrals.

Omega_E  = { w in [0,1) : some quotient in E has  sum_den [b w] < sum_num [a w] }
Omega'_E = { w in [0,1) : some quotient in E and some pairing of its numerator
             and denominator into two sum-matched pairs has both inequalities }
"""
from fractions import Fraction as Fr
from itertools import combinations
from . import group
from decimal import Decimal as D
from .prec import loggamma, digamma

_PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


_L4 = []
_CACHE = None


def _cache_path():
    import os
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "_level4.json")


def level4_quotients():
    """The 30 level-4 quotients (numerator symbols, denominator symbols).

    The group closure takes ~14 s, so the result is cached on disk; it is
    derived, not transcribed, and tests/test_group.py re-derives it."""
    global _CACHE
    if _L4:
        return list(_L4)
    import json
    import os
    cp = _cache_path()
    if os.path.exists(cp):
        with open(cp) as fh:
            _L4[:] = [(tuple(a), tuple(b)) for a, b in json.load(fh)]
        return list(_L4)
    _n, q, _lv = group.level_table()
    out = sorted((num, den) for (lv, num, den) in q if lv == 4)
    _L4[:] = out
    try:
        import json
        with open(_cache_path(), "w") as fh:
            json.dump([[list(a), list(b)] for a, b in out], fh)
    except OSError:
        pass
    return list(out)


def symbol_values(t):
    names = group.BASE + tuple(sorted(group.PRIMED))
    vals = list(t.as_tuple()) + list(t.primed())
    return dict(zip(names, vals))


def _pairings(num, den):
    """Partitions of the numerator and denominator values into two pairs each
    with matching pair sums, as (5.9)-(5.10) require."""
    out = []
    for (i, j) in _PAIRS:
        a1 = (num[i], num[j])
        a2 = tuple(num[k] for k in range(4) if k not in (i, j))
        for (k, l) in _PAIRS:
            b1 = (den[k], den[l])
            b2 = tuple(den[m] for m in range(4) if m not in (k, l))
            if sum(b1) == sum(a1) and sum(b2) == sum(a2):
                out.append((b1, a1, b2, a2))
    return out


def grid(t):
    """Breakpoints and cell midpoints of [0,1) for the tuple's sixteen integers."""
    pts = {Fr(0), Fr(1)}
    for v in set(t.all16()):
        if v > 0:
            for k in range(1, v + 1):
                pts.add(Fr(k, v))
    pts = sorted(pts)
    cells = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    return cells, [ (a + b) / 2 for a, b in cells ]


def indicators(t, quotients, pair=False):
    """Boolean list over grid cells: is the cell inside the union for this E?"""
    sv = symbol_values(t)
    cells, mids = grid(t)
    hits = [False] * len(cells)
    for (num, den) in quotients:
        nv = [sv[s] for s in num]
        dv = [sv[s] for s in den]
        if not pair:
            for ci, w in enumerate(mids):
                if hits[ci]:
                    continue
                if sum(int(v * w) for v in dv) < sum(int(v * w) for v in nv):
                    hits[ci] = True
        else:
            prs = symbol_pairings(num, den)
            for ci, w in enumerate(mids):
                if hits[ci]:
                    continue
                for (b1, a1, b2, a2) in prs:
                    if (sum(int(sv[s] * w) for s in b1) < sum(int(sv[s] * w) for s in a1)
                            and sum(int(sv[s] * w) for s in b2) < sum(int(sv[s] * w) for s in a2)):
                        hits[ci] = True
                        break
    return cells, hits


def intervals(cells, hits):
    """Maximal intervals of the union."""
    out = []
    for (cell, h) in zip(cells, hits):
        if not h:
            continue
        if out and out[-1][1] == cell[0]:
            out[-1] = (out[-1][0], cell[1])
        else:
            out.append((cell[0], cell[1]))
    return out


def _dec(q):
    """Exact Decimal for a Fraction."""
    return D(q.numerator) / D(q.denominator)


def dpsi_integral(ivs):
    """Integral over the intervals of the measure dpsi, i.e. sum of psi(b)-psi(a)
    with psi = Gamma'/Gamma.  (Integrating psi dx instead would give the
    logGamma difference and the wrong, negative, numbers.)"""
    tot = D(0)
    for (a, b) in ivs:
        tot += digamma(_dec(b)) - digamma(_dec(a))
    return tot


def dpsi_integral_float(ivs):
    from math import lgamma
    return sum(lgamma(b) - lgamma(a) for (a, b) in ivs)


def theta_power(lam):
    el = group.ID
    for _ in range(lam % 8):
        el = group.compose(group.gen_theta(), el)
    return el


def paper_E():
    """The 15 level-4 quotients Rhin-Viola choose for their tuple, per their table."""
    fam = [
        (("h", "k", "l", "r"), ("h'", "m'", "q'", "r'"), (0, 1, 3, 4, 5, 7)),   # phi theta^2 phi
        (("h", "j", "l", "q"), ("l'", "q'", "r'", "s'"), (0, 1, 4, 5)),         # phi theta^6 phi
        (("h", "j", "m", "q"), ("j'", "k'", "q'", "r'"), (0, 1, 2, 3)),         # chi theta^3 chi
        (("j", "l", "q", "s"), ("j'", "l'", "q'", "s'"), (1,)),                 # theta chi theta^2 chi
    ]
    out = []
    for (num, den, lams) in fam:
        for lam in lams:
            el = theta_power(lam)
            out.append((tuple(group.canon(group.VEC[group.canon(s)]) and group.VEC[s] for s in num),
                        tuple(group.VEC[s] for s in den)))
    return out


def _zero_form(v):
    for a in range(-6, 7):
        for b in range(-6, 7):
            if all(v[i] == a * group.R1[i] + b * group.R2[i] for i in range(8)):
                return True
    return False


def symbol_pairings(num, den):
    """Tuple-independent pairings: the sum equality is an identity in the symbols,
    which is what (5.9)-(5.10) and the paper's 'equations analogous' require."""
    out = []
    for (i, j) in _PAIRS:
        a1 = (num[i], num[j])
        a2 = tuple(num[k] for k in range(4) if k not in (i, j))
        for (k, l) in _PAIRS:
            b1 = (den[k], den[l])
            b2 = tuple(den[m2] for m2 in range(4) if m2 not in (k, l))
            d1 = [sum(group.VEC[s][i2] for s in b1) - sum(group.VEC[s][i2] for s in a1)
                  for i2 in range(8)]
            d2 = [sum(group.VEC[s][i2] for s in b2) - sum(group.VEC[s][i2] for s in a2)
                  for i2 in range(8)]
            if _zero_form(d1) and _zero_form(d2):
                out.append((b1, a1, b2, a2))
    return out
