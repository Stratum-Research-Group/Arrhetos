"""The Rhin-Viola permutation group Phi = <phi, chi, theta, sigma>.

Each generator is a linear map on (h,j,k,l,m,q,r,s).  Its rows are linear forms
that equal one of the sixteen integers (2.7)+(4.7) on the constraint surface
h+m=k+r, j+q=l+s.  Two forms equal on that surface differ by a combination of
R1 = h-k+m-r and R2 = j-l+q-s, so every row is reduced to its canonical symbol
before composition.  This is exactly the action of Phi on the sixteen integers
that the paper uses.
"""
BASE = ("h", "j", "k", "l", "m", "q", "r", "s")

UNIT = {name: tuple(1 if i == k else 0 for i in range(8)) for k, name in enumerate(BASE)}
PRIMED = {
    "h'": (1, -1, 0, 1, 0, 0, 0, 0),    # h + l - j
    "j'": (0, 1, -1, 0, 1, 0, 0, 0),    # j + m - k
    "k'": (0, 0, 1, -1, 0, 1, 0, 0),    # k + q - l
    "l'": (0, 0, 0, 1, -1, 0, 1, 0),    # l + r - m
    "m'": (0, 0, 0, 0, 1, -1, 0, 1),    # m + s - q
    "q'": (1, 0, 0, 0, 0, 1, -1, 0),    # q + h - r
    "r'": (0, 1, 0, 0, 0, 0, 1, -1),    # r + j - s
    "s'": (-1, 0, 1, 0, 0, 0, 0, 1),    # s + k - h
}
FORM = dict(UNIT)
FORM.update(PRIMED)
VEC = {name: v for name, v in FORM.items()}
CANON = {v: name for name, v in FORM.items()}

R1 = (1, 0, -1, 0, 1, 0, -1, 0)          # h - k + m - r
R2 = (0, 1, 0, -1, 0, 1, 0, -1)          # j - l + q - s


def canon(vec):
    """The symbol a form equals on the constraint surface."""
    hits = set()
    for a in range(-4, 5):
        for b in range(-4, 5):
            f = tuple(vec[i] - a * R1[i] - b * R2[i] for i in range(8))
            nm = CANON.get(f)
            if nm is not None:
                hits.add(nm)
    if len(hits) != 1:
        raise AssertionError("form %r is not one of the sixteen (%r)" % (vec, hits))
    return hits.pop()


def mk(rows):
    """Element from a list of eight symbol names."""
    return tuple(rows)


def compose(a, b):
    """a after b, at symbol level."""
    out = []
    for i in range(8):
        v = [0] * 8
        for k in range(8):
            c = VEC[a[i]][k]
            if c:
                for j in range(8):
                    v[j] += c * VEC[b[k]][j]
        out.append(canon(tuple(v)))
    return tuple(out)


def apply(el, t):
    """Act on an 8-tuple of integers."""
    return tuple(sum(VEC[el[i]][k] * t[k] for k in range(8)) for i in range(8))


ID = tuple(BASE)


def gen_theta():
    return tuple(BASE[(i + 1) % 8] for i in range(8))


def gen_sigma():
    return tuple(BASE[o] for o in (2, 1, 0, 7, 6, 5, 4, 3))


def gen_phi():
    return ("q'", "j", "k", "r'", "m", "r", "q", "s")


def gen_chi():
    return ("h", "q'", "k", "l", "m", "j'", "r", "s")


THETA_GENS = (gen_theta(), gen_sigma())
PHI_GENS = (gen_phi(), gen_chi(), gen_theta(), gen_sigma())


def closure(gens):
    seen = {ID}
    frontier = [ID]
    while frontier:
        nxt = []
        for a in frontier:
            for g in gens:
                c = compose(g, a)
                if c not in seen:
                    seen.add(c)
                    nxt.append(c)
        frontier = nxt
    return seen


def quotient(el):
    """(level, numerator symbols, denominator symbols) of the factorial quotient (4.5)."""
    names = list(el)
    num = tuple(sorted(n for n in BASE if n not in names))
    den = tuple(sorted(n for n in names if n in PRIMED))
    return len(den), num, den


def level_table(gens=PHI_GENS):
    G = closure(gens)
    q = {}
    for el in G:
        q.setdefault(quotient(el), []).append(el)
    levels = {}
    for (lv, _n, _d) in q:
        levels[lv] = levels.get(lv, 0) + 1
    return len(G), q, levels
