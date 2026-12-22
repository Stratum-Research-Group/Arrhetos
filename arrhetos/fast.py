"""Float64 screening path for the census.  Same formulas as the exact modules,
written independently of the Decimal ones so the two can be cross-checked."""
import math
from math import lgamma

import numpy as np

from . import group, omega

_NAMES = group.BASE + tuple(sorted(group.PRIMED))
_IDX = {n: i for i, n in enumerate(_NAMES)}
_PREP = {}


def prep():
    if _PREP:
        return _PREP
    Q = omega.level4_quotients()
    num = np.array([[_IDX[s] for s in q[0]] for q in Q], dtype=np.int64)
    den = np.array([[_IDX[s] for s in q[1]] for q in Q], dtype=np.int64)
    # weight matrices: rows are +1 on denominator symbols, -1 on numerator ones
    W = np.zeros((len(Q), 16))
    for i, (nq, dq) in enumerate(Q):
        for sname in dq:
            W[i, _IDX[sname]] += 1
        for sname in nq:
            W[i, _IDX[sname]] -= 1
    rows = []
    for (nq, dq) in Q:
        for (b1, a1, b2, a2) in omega.symbol_pairings(nq, dq):
            for (bp, ap) in ((b1, a1), (b2, a2)):
                row = np.zeros(16)
                for sname in bp:
                    row[_IDX[sname]] += 1
                for sname in ap:
                    row[_IDX[sname]] -= 1
                rows.append(row)
    W2 = np.array(rows)
    _PREP.update(num=num, den=den, W=W, W2=W2, npair=len(rows) // 2)
    return _PREP


_GRID = {}


def grid_for(vals):
    # One grid per maximum value covers every breakpoint k/v with v <= max, so
    # it is a refinement of the tuple's own grid and gives the same integrals
    # while costing one construction per max instead of one per tuple.
    key = max(vals)
    g = _GRID.get(key)
    if g is not None:
        return g
    pts = {0.0, 1.0}
    for v in range(1, key + 1):
        for k in range(1, v + 1):
            pts.add(k / v)
    b = np.array(sorted(pts))
    mids = (b[:-1] + b[1:]) / 2.0
    # psi(0) is undefined; by Lemma 5.1 no cell touching 0 lies in Omega,
    # so its weight is never used.
    w = _digamma(b[1:]) - _digamma(b[:-1])
    w[0] = 0.0
    g = (mids, w)
    if len(_GRID) < 400000:
        _GRID[key] = g
    return g


_BERN = ((1.0 / 6, 1), (-1.0 / 30, 2), (1.0 / 42, 3), (-1.0 / 30, 4),
         (5.0 / 66, 5), (-691.0 / 2730, 6))


def _digamma(x):
    """digamma on scalars or numpy arrays (vectorised for the census)."""
    x = np.asarray(x, dtype=float)
    r = np.zeros_like(x)
    while np.any(x < 12):
        m = x < 12
        r = np.where(m, r - 1.0 / np.where(m, x, 1.0), r)
        x = np.where(m, x + 1.0, x)
    inv = 1.0 / x
    i2 = inv * inv
    s = np.zeros_like(x)
    p = i2.copy()
    for b, n in _BERN:
        s = s + b / (2 * n) * p
        p = p * i2
    return r + np.log(x) - 0.5 * inv - s


def _dpsi(a, b):
    return float(_digamma(b) - _digamma(a))


def omega_ints(vals):
    """(int dpsi over Omega_E, int dpsi over Omega'_E) for the sixteen values."""
    P = prep()
    mids, w = grid_for(vals)
    v = np.array(vals, dtype=np.int64)
    F = np.floor(v[:, None] * mids[None, :])
    cond = ((P["W"] @ F) < 0).any(0)
    iE = float((cond * w).sum())
    cond2 = ((P["W2"] @ F) < 0).reshape(-1, 2, F.shape[1]).all(1).any(0)
    iE2 = float((cond2 * w).sum())
    return iE, iE2


def _grad(t, x, y, z):
    h, j, k, l, m, q, r, s = t
    n = q + h - r
    d = 1 - (1 - x * y) * z
    try:
        return (h / x - l / (1 - x) - n * y * z / d,
                k / y - s / (1 - y) - n * x * z / d,
                j / z - q / (1 - z) + n * (1 - x * y) / d)
    except ZeroDivisionError:
        return (float("inf"),) * 3


def _norm(t, p):
    g = _grad(t, *p)
    return max(abs(g[0]), abs(g[1]), abs(g[2]))


def _newton(t, x, y, z, iters=60, positive=True, lo=-1e4):
    """Damped Newton on grad log f = 0.  The undamped version diverges on small
    tuples, where the step overshoots the cube."""
    h, j, k, l, m, q, r, s = t
    n = q + h - r
    f0 = _norm(t, (x, y, z))
    for _ in range(iters):
        d = 1 - (1 - x * y) * z
        if d == 0:
            return None
        gx, gy, gz = _grad(t, x, y, z)
        if max(abs(gx), abs(gy), abs(gz)) < 1e-14:
            return x, y, z
        ddx, ddy, ddz = y * z, x * z, -(1 - x * y)
        d2 = d * d
        a11 = -h / (x * x) - l / ((1 - x) ** 2) + n * y * z * ddx / d2
        a12 = -n * z / d + n * y * z * ddy / d2
        a13 = -n * y / d + n * y * z * ddz / d2
        a21 = -n * z / d + n * x * z * ddx / d2
        a22 = -k / (y * y) - s / ((1 - y) ** 2) + n * x * z * ddy / d2
        a23 = -n * x / d + n * x * z * ddz / d2
        a31 = -n * y / d - n * (1 - x * y) * ddx / d2
        a32 = -n * x / d - n * (1 - x * y) * ddy / d2
        a33 = -j / (z * z) - q / ((1 - z) ** 2) - n * (1 - x * y) * ddz / d2
        det = (a11 * (a22 * a33 - a23 * a32) - a12 * (a21 * a33 - a23 * a31)
               + a13 * (a21 * a32 - a22 * a31))
        if det == 0:
            return None
        b1, b2, b3 = -gx, -gy, -gz
        sx = (b1 * (a22 * a33 - a23 * a32) - a12 * (b2 * a33 - a23 * b3)
              + a13 * (b2 * a32 - a22 * b3)) / det
        sy = (a11 * (b2 * a33 - a23 * b3) - b1 * (a21 * a33 - a23 * a31)
              + a13 * (a21 * b3 - b2 * a31)) / det
        sz = (a11 * (a22 * b3 - b2 * a32) - a12 * (a21 * b3 - b2 * a31)
              + b1 * (a21 * a32 - a22 * a31)) / det
        step = 1.0
        for _ in range(8):
            nx, ny, nz = x + step * sx, y + step * sy, z + step * sz
            if positive and not (nx > 0 and ny > 0 and nz > 0):
                step *= 0.5
                continue
            if (not positive) and not (lo < nx < 0 and lo < ny < 0 and lo < nz < 0):
                step *= 0.5
                continue
            if _norm(t, (nx, ny, nz)) < f0 or step < 0.05:
                break
            step *= 0.5
        x, y, z = nx, ny, nz
        f0 = _norm(t, (x, y, z))
    if _norm(t, (x, y, z)) > 1e-13:
        return None
    return x, y, z


def _logf_abs(t, x, y, z):
    h, j, k, l, m, q, r, s = t
    n = q + h - r
    d = 1 - (1 - x * y) * z
    try:
        return (h * math.log(abs(x)) + l * math.log(abs(1 - x))
                + k * math.log(abs(y)) + s * math.log(abs(1 - y))
                + j * math.log(abs(z)) + q * math.log(abs(1 - z))
                - n * math.log(abs(d)))
    except (ValueError, ZeroDivisionError):
        return None


INT_STARTS = ((0.4, 0.45, 0.85), (0.5, 0.5, 0.5), (0.2, 0.3, 0.7), (0.6, 0.6, 0.9),
              (0.5, 0.3, 0.5), (0.3, 0.5, 0.6), (0.7, 0.4, 0.9), (0.2, 0.2, 0.2),
              (0.9, 0.9, 0.95), (0.5, 0.5, 0.95))
EXT_STARTS = ((-3.0, -1.8, -1.0), (-2.0, -2.0, -2.0), (-5.0, -1.2, -0.9),
              (-1.5, -4.0, -1.5), (-10.0, -0.5, -0.5), (-0.6, -10.0, -0.5),
              (-1.5, -1.5, -1.0), (-4.0, -0.5, -1.0), (-20.0, -0.3, -0.3),
              (-50.0, -0.2, -0.2), (-100.0, -0.3, -0.3), (-1.2, -20.0, -0.3))


_SEED = {"in": None, "out": None}


def measure_fast(t, starts=INT_STARTS, ext=EXT_STARTS):
    """(c0, c1, M, N, Q, iE, iE2, c2, mu) in float64, or None.

    The last successful pair of stationary points is tried first: the census
    walks the box in a smooth order, so consecutive tuples are close and Newton
    converges in two or three steps from the previous answer.
    """
    ins = None
    order = ([_SEED["in"]] if _SEED["in"] else []) + list(starts)
    for st in order:
        p = _newton(t, *st)
        if p and 0 < p[0] < 1 and 0 < p[1] < 1 and 0 < p[2] < 1:
            ins = p
            break
    out = None
    for st in ([_SEED["out"]] if _SEED["out"] else []) + list(ext):
        p = _newton(t, *st, positive=False)
        if (p and -1e4 < p[0] < 0 and -1e4 < p[1] < 0 and -1e4 < p[2] < 0
                and p[0] * p[1] > 1 and p[2] < 1 / (1 - p[0] * p[1])):
            out = p
            break
    if ins is None or out is None:
        return None
    _SEED["in"] = ins
    _SEED["out"] = out
    c0 = -_logf_abs(t, *ins)
    c1 = _logf_abs(t, *out)
    vals = list(t) + list(_primed(t))
    srt = sorted(vals, reverse=True)
    M, N, Q = srt[0], srt[1], srt[2]
    iE, iE2 = omega_ints(vals)
    c2 = M + N + Q - iE - iE2
    gap = c0 - c2
    mu = (c0 + c1) / gap if gap > 0 else float("inf")
    return c0, c1, M, N, Q, iE, iE2, c2, mu


def _primed(t):
    h, j, k, l, m, q, r, s = t
    return (h + l - j, j + m - k, k + q - l, l + r - m,
            m + s - q, q + h - r, r + j - s, s + k - h)
