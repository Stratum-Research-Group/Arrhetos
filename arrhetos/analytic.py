"""The Rhin-Viola integrand f, its stationary points, and the exponents c0, c1."""
from decimal import Decimal as D
from .prec import loggamma

INTERIOR_STARTS = [(D("0.4"), D("0.45"), D("0.85")), (D("0.5"), D("0.5"), D("0.5")),
                   (D("0.2"), D("0.3"), D("0.7")), (D("0.6"), D("0.6"), D("0.9")),
                   (D("0.5"), D("0.3"), D("0.5")), (D("0.3"), D("0.5"), D("0.6")),
                   (D("0.7"), D("0.4"), D("0.9")), (D("0.2"), D("0.2"), D("0.2")),
                   (D("0.9"), D("0.9"), D("0.95")), (D("0.5"), D("0.5"), D("0.95"))]
EXTERIOR_STARTS = [(D(-3), D("-1.8"), D(-1)), (D(-2), D(-2), D(-2)),
                   (D(-5), D("-1.2"), D("-0.9")), (D("-1.5"), D(-4), D("-1.5")),
                   (D(-10), D("-0.5"), D("-0.5")), (D("-0.6"), D(-10), D("-0.5")),
                   (D("-1.5"), D("-1.5"), D(-1)), (D(-4), D("-0.5"), D(-1)),
                   (D(-20), D("-0.3"), D("-0.3")), (D(-50), D("-0.2"), D("-0.2")),
                   (D(-100), D("-0.3"), D("-0.3")), (D("-1.2"), D(-20), D("-0.3"))]


class RVTuple:
    """h, j, k, l, m, q, r, s with h+m = k+r, j+q = l+s and the (4.7) integers."""

    __slots__ = ("h", "j", "k", "l", "m", "q", "r", "s",
                 "hp", "jp", "kp", "lp", "mp", "qp", "rp", "sp")

    def __init__(self, h, j, k, l, m, q, r, s):
        self.h, self.j, self.k, self.l = h, j, k, l
        self.m, self.q, self.r, self.s = m, q, r, s
        self.hp = h + l - j
        self.jp = j + m - k
        self.kp = k + q - l
        self.lp = l + r - m
        self.mp = m + s - q
        self.qp = q + h - r
        self.rp = r + j - s
        self.sp = s + k - h

    def as_tuple(self):
        return (self.h, self.j, self.k, self.l, self.m, self.q, self.r, self.s)

    def primed(self):
        return (self.hp, self.jp, self.kp, self.lp, self.mp, self.qp, self.rp, self.sp)

    def all16(self):
        return self.as_tuple() + self.primed()

    def valid(self):
        return (min(self.as_tuple()) >= 0
                and self.h + self.m == self.k + self.r
                and self.j + self.q == self.l + self.s
                and min(self.primed()) >= 0)

    def MNQ(self):
        t = sorted(self.all16(), reverse=True)
        return t[0], t[1], t[2]

    def __repr__(self):
        return "RVTuple(%d,%d,%d,%d,%d,%d,%d,%d)" % self.as_tuple()


def logf_signed(t, x, y, z):
    """(sign, log|f|) for f of (5.15).  f is signed outside the cube, so the
    logarithm is taken factor by factor on absolute values with the sign tracked."""
    one = D(1)
    sign = 1
    total = D(0)
    for base, coef in ((x, t.h), (one - x, t.l), (y, t.k), (one - y, t.s),
                       (z, t.j), (one - z, t.q)):
        if coef == 0:
            continue
        if base == 0:
            raise ZeroDivisionError("log f at a zero factor")
        if base < 0:
            if coef % 2:
                sign = -sign
            total += coef * (-base).ln()
        else:
            total += coef * base.ln()
    d = one - (one - x * y) * z
    n = t.qp
    if d < 0:
        if n % 2:
            sign = -sign
        total -= n * (-d).ln()
    elif d > 0:
        total -= n * d.ln()
    else:
        raise ZeroDivisionError("log f on the singular surface")
    return sign, total


def logf_val(t, x, y, z):
    """log|f| (the interior stationary point makes f > 0)."""
    return logf_signed(t, x, y, z)[1]


def f_val(t, x, y, z):
    sign, lg = logf_signed(t, x, y, z)
    return sign, lg.exp()


def grad_logf(t, x, y, z):
    """d/dx, d/dy, d/dz of log f, the stationary-point equations."""
    one = D(1)
    n = D(t.qp)
    d = one - (one - x * y) * z
    gx = t.h / x - t.l / (one - x) - n * y * z / d
    gy = t.k / y - t.s / (one - y) - n * x * z / d
    gz = t.j / z - t.q / (one - z) + n * (one - x * y) / d
    return gx, gy, gz


def _gmax(t, x, y, z):
    return max(abs(v) for v in grad_logf(t, x, y, z))


def _solve3(a, b):
    """Gauss elimination with partial pivoting on a 3x3 Decimal system."""
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(3):
        p = max(range(c, 3), key=lambda i: abs(m[i][c]))
        if m[p][c] == 0:
            return None
        m[c], m[p] = m[p], m[c]
        for i in range(3):
            if i != c:
                fac = m[i][c] / m[c][c]
                for k2 in range(c, 4):
                    m[i][k2] -= fac * m[c][k2]
    return [m[i][3] / m[i][i] for i in range(3)]


def newton(t, start, iters=80, tol=D("1e-45"), positive=True, lo=D(-10000)):
    """Solve grad log f = 0 from start; returns (x,y,z,residual) or None."""
    x, y, z = (D(v) for v in start)
    one = D(1)
    for _ in range(iters):
        g = grad_logf(t, x, y, z)
        if max(abs(v) for v in g) < tol:
            break
        n = D(t.qp)
        d = one - (one - x * y) * z
        ddx, ddy, ddz = y * z, x * z, -(one - x * y)
        d2 = d * d
        a11 = -t.h / (x * x) - t.l / ((one - x) ** 2) + n * y * z * ddx / d2
        a12 = -n * z / d + n * y * z * ddy / d2
        a13 = -n * y / d + n * y * z * ddz / d2
        a21 = -n * z / d + n * x * z * ddx / d2
        a22 = -t.k / (y * y) - t.s / ((one - y) ** 2) + n * x * z * ddy / d2
        a23 = -n * x / d + n * x * z * ddz / d2
        a31 = -n * y / d - n * (one - x * y) * ddx / d2
        a32 = -n * x / d - n * (one - x * y) * ddy / d2
        a33 = -t.j / (z * z) - t.q / ((one - z) ** 2) - n * (one - x * y) * ddz / d2
        step = _solve3([[a11, a12, a13], [a21, a22, a23], [a31, a32, a33]], [-v for v in g])
        if step is None:
            return None
        f0 = _gmax(t, x, y, z)
        lam = D(1)
        for _ in range(8):
            nx, ny, nz = x + lam * step[0], y + lam * step[1], z + lam * step[2]
            if positive and not (nx > 0 and ny > 0 and nz > 0):
                lam /= 2
                continue
            if (not positive) and not (lo < nx < 0 and lo < ny < 0 and lo < nz < 0):
                lam /= 2
                continue
            if _gmax(t, nx, ny, nz) < f0 or lam < D("0.05"):
                break
            lam /= 2
        x, y, z = nx, ny, nz
    res = max(abs(v) for v in grad_logf(t, x, y, z))
    return x, y, z, res


def stationary_points(t):
    """(x0,y0,z0) inside the cube and (x1,y1,z1) outside, each with its residual."""
    inside = None
    for s0 in INTERIOR_STARTS:
        r = newton(t, s0)
        if r and r[3] < D("1e-40") and 0 < r[0] < 1 and 0 < r[1] < 1 and 0 < r[2] < 1:
            inside = r
            break
    outside = None
    for s1 in EXTERIOR_STARTS:
        r = newton(t, s1, positive=False)
        if (r and r[3] < D("1e-40") and D(-10000) < r[0] < 0 and D(-10000) < r[1] < 0
                and D(-10000) < r[2] < 0
                and r[0] * r[1] > 1 and r[2] < 1 / (1 - r[0] * r[1])):
            outside = r
            break
    return inside, outside


def c0_c1(t):
    """c0 = -log f(x0,y0,z0), c1 = log|f(x1,y1,z1)| plus the two residuals."""
    ins, out = stationary_points(t)
    if ins is None or out is None:
        return None
    c0 = -logf_val(t, ins[0], ins[1], ins[2])
    c1 = logf_val(t, out[0], out[1], out[2])   # = log|f(x1,y1,z1)|
    return c0, c1, ins, out
