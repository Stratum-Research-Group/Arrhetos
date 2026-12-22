"""c2 = M + N + Q - int_Omega dpsi - int_Omega' dpsi, and mu = (c0+c1)/(c0-c2)."""
from decimal import Decimal as D
from .analytic import RVTuple, c0_c1
from . import omega


def measure(t, quotients=None, digits=30):
    """Full measure record for a tuple, or None if the stationary points fail."""
    if quotients is None:
        quotients = omega.level4_quotients()
    r = c0_c1(t)
    if r is None:
        return None
    c0, c1, ins, out = r
    M, N, Q = t.MNQ()
    cells, hits = omega.indicators(t, quotients, pair=False)
    ivE = omega.intervals(cells, hits)
    cells2, hits2 = omega.indicators(t, quotients, pair=True)
    ivE2 = omega.intervals(cells2, hits2)
    iE = omega.dpsi_integral(ivE)
    iE2 = omega.dpsi_integral(ivE2)
    c2 = D(M + N + Q) - iE - iE2
    gap = c0 - c2
    mu = (c0 + c1) / gap if gap > 0 else None
    return {
        "tuple": t.as_tuple(),
        "primed": t.primed(),
        "MNQ": (M, N, Q),
        "x0": ins[0], "y0": ins[1], "z0": ins[2],
        "x1": out[0], "y1": out[1], "z1": out[2],
        "resid0": ins[3], "resid1": out[3],
        "c0": c0, "c1": c1,
        "int_OmegaE": iE, "int_OmegaE2": iE2,
        "c2": c2, "gap": gap, "mu": mu,
        "n_intervals": (len(ivE), len(ivE2)),
        "intervals_E": ivE, "intervals_E2": ivE2,
        "quotients": quotients,
    }
