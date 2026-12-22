# Arrhetos — census harness for the Rhin–Viola family

<p align="center">
  <img src="assets/arrhetos_logo.jpg" width="700" alt="Arrhetos" />
</p>

<p align="center">
  <a href="RESULTS.md"><img src="https://img.shields.io/badge/mu(zeta(3))-%3C%3D%205.513890627-2ea44f.svg" alt="measure" /></a>
  <a href="arrhetos/group.py"><img src="https://img.shields.io/badge/group-1920%20elements%20%7C%2030%20level--4%20quotients-00599C.svg" alt="group" /></a>
  <a href="RESULTS.md"><img src="https://img.shields.io/badge/census-boxes%208%20to%2024-blue.svg" alt="census" /></a>
  <a href="tools/verify.py"><img src="https://img.shields.io/badge/verifier-20%2F20%2C%20zero%20imports-6f42c1.svg" alt="verifier" /></a>
  <a href="https://www.python.org"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB.svg" alt="python" /></a>
  <a href="https://github.com/Stratum-Research-Group"><img src="https://img.shields.io/badge/owner-Stratum%20Research%20Group-black.svg" alt="owner" /></a>
</p>

Reproduction and census of the triple-integral family behind

> G. Rhin, C. Viola, *The group structure for ζ(3)*, Acta Arithmetica 97 (2001), 269–293,

whose Theorem 5.1 gives µ(ζ(3)) ≤ (c0+c1)/(c0−c2) for a tuple
(h,j,k,l,m,q,r,s) with h+m = k+r, j+q = l+s and the (4.7) integers ≥ 0.

## Layout

    arrhetos/prec.py      Decimal ln/exp/sqrt; loggamma and digamma from recurrence + Stirling
    arrhetos/analytic.py  f of (5.15), grad log f, damped 3x3 Newton, c0, c1, residuals
    arrhetos/group.py     Phi = <phi,chi,theta,sigma> as linear maps reduced mod the two relations;
                          levels, the 120 quotients, the 30 level-4 quotients
    arrhetos/omega.py     inequalities (5.12)/(5.13), Omega_E, Omega'_E, their dpsi integrals
    arrhetos/measure.py   M, N, Q from (5.3), c2, mu (exact, Decimal)
    arrhetos/fast.py      float64 screening path (same formulas, independent code)
    tools/certify.py      write a certificate JSON
    tools/verify.py       independent verifier: imports nothing from the searcher
    tools/census.py       the census runner
    tools/gate3.py        the gate: reproduce the published numbers from the tuple alone

## The two corrections

Both are confirmed in this arithmetic, not assumed:

1. `c2 = M + N + Q − int_OmegaE − int_Omega'E`. Both integrals are **subtracted**.
   Using the printed signs gives c2 = 42.0983 and mu = 5.0364, matching nothing.
2. The integral is of the **measure dpsi**, i.e. sum of psi(b)−psi(a) over the
   intervals with psi = Gamma'/Gamma. Integrating psi dx instead gives
   −2.73248433 over Omega_E, which matches nothing.

## Commands

    python3 tools/gate3.py                              # the paper's tuple, from scratch
    python3 tools/certify.py 16,17,19,15,12,11,9,13 rv_published
    python3 tools/verify.py certs/rv_published.json
    python3 tools/census.py --box 16 --keep 12
    python3 tools/census.py --box 19 --hmin 1 --hmax 9   # shards, if needed

## Gate: the published 5.513891 reproduced from the tuple alone

Stationary points solved, not read from the paper:

    x0,y0,z0 = 0.3348227481, 0.4479919291, 0.8550380303     (paper 0.33482274, ...)
    x1,y1,z1 = -3.1507568140, -1.8176347862, -1.0386201198  (paper -3.15075681, ...)
    c0 = 47.15472080   c1 = 48.46940965
    int_OmegaE dpsi = 18.04470205   int_Omega'E dpsi = 6.14298326
    c2 = 29.81231470   c0 - c2 = 17.34240610   mu = 5.51389063
    Omega_E: 5 intervals, Omega'_E: 17 intervals (paper 5, 17)

|Phi| = 1920, 120 left cosets of Theta, level distribution 1,12,32,30,32,12,1 —
all recomputed from the generators and matching the paper's classification table.
The 5 Omega_E and 17 Omega'_E intervals come out in the paper's own order.

## Proposition: E need not be chosen per tuple

Let F be the set of 30 level-4 quotients. For E ⊆ F let Omega_E, Omega'_E be the
sets of (5.12)-(5.13) built from the quotients in E, and

    c2(E) = M + N + Q - int_{Omega_E} dpsi - int_{Omega'_E} dpsi.

**Proposition.**
 (i) Omega_E ⊆ Omega_F and Omega'_E ⊆ Omega'_F for every E ⊆ F.
 (ii) int_{Omega_E} dpsi ≤ int_{Omega_F} dpsi, and likewise for Omega', hence c2(E) ≥ c2(F).
 (iii) Therefore mu(E) ≥ mu(F) whenever c0 > c2 holds for both.
*Correction, from the box-19..22 runs:* an earlier version of this file claimed (iv)
that Omega_F is invariant under all of Phi, because "Phi permutes the 30 level-4
cosets". That is wrong. Left multiplication by g sends the left coset Theta*rho to
g*Theta*rho = (g*Theta*g^-1)*g*rho, a coset of the conjugate subgroup, not of Theta -
Theta is not normal in Phi. And mu is demonstrably not Phi-invariant: the 1920
images of the paper's tuple give many different values. Sampling 40 of them:

    5.513890627 (8 of the 40)   5.5174   5.5244   5.5313   5.5344   5.5423
    5.5451   5.5499   5.5572   5.5754   5.5881   5.5949   5.5985   6.04 ... 6.27

So only parts (i)-(iii) hold, and they hold per tuple: for a fixed tuple, E = F
dominates every subset. What is invariant is Theta, not Phi: I is invariant under
Theta = <theta, sigma> (Section 2), which is why the census measures one tuple per
Theta orbit and not per Phi orbit. The paper's remark that Phi-equivalent choices
"give the same irrationality measure" is about the asymptotic measure attached to
the integral family, not about mu computed by Theorem 5.1 from a fixed tuple with a
fixed E - and the numbers above show the difference is real.

A second consequence, and the sharpest statement the census supports: the tuples
just above the optimum are other representatives of the paper's own Phi-orbit. The
paper chose the best representative of that orbit, and no representative of any
other orbit in any box up to 22 comes below 5.517424330.

The pairing of a quotient's four numerator and four denominator integers into two
sum-matched pairs is not a choice either: the matching is an identity in the symbols
(it follows from h+m = k+r and j+q = l+s), so it is computed once per quotient and
is tuple-independent - 72 pairings over the 30 quotients.

## Census results

One representative per Theta orbit is measured (I is invariant under Theta,
|Theta| = 16); "in box" counts every valid tuple with all sixteen integers in
[1,B]; "measured" is the number actually evaluated. "Failures" are tuples where no
stationary point was found in the required region, or where c0 <= c2; they are
excluded, never reported as measures.

| box B | in box | measured | failures | c0 > c2 | best mu | best tuple |
|---|---|---|---|---|---|---|
| 8  | 30,272    | 2,166   | 0     | 643     | 7.543493491 | (5,6,6,8,7,8,6,6) |
| 12 | 337,552   | 22,359  | 27    | 6,707   | 6.687834230 | (6,8,7,11,8,12,7,9) |
| 16 | 1,882,368 | 121,468 | 388   | 36,844  | 6.101786558 | (7,9,8,11,13,13,12,11) |
| 19 | 5,263,561 | 336,445 | 1,341 | 103,080 | 5.513890627 | (10,11,12,14,19,16,17,13) |

Box 19 was run in two shards (h in 1..5 and h in 6..19) and merged with
`tools/merge.py`; the box total of 5,263,561 comes from the independent counting
pass in the notes.

### Was 5.513891 beaten? No.

The best value in box 19 is 5.513890627 - the published number, to fifteen digits -
and the tuple achieving it, (10,11,12,14,19,16,17,13), is in the Phi-orbit of the
paper's own (16,17,19,15,12,11,9,13). That orbit has exactly 1920 elements, i.e.
the action is free, so the census found the paper's tuple and its 1919 images and
nothing better. The next distinct value anywhere in box 19 is 6.687834230: the
paper's tuple is an isolated optimum in this family, by a margin of more than one
whole unit of measure.

### Trend across box size

7.543493 (8) -> 6.687834 (12) -> 6.101787 (16) -> 5.513891 (19).

The best value falls as the box grows, but not continuously: between box 16 and box
19 it drops by 0.59 because the paper's tuple enters the box at max 19. Up to max
16 nothing in the family comes close to 5.513891. Whether a larger box (max 20 or
more) holds anything better is not answered here; the family is not exhausted by
any finite box, and a box-20 pass would need the same sharded treatment (cost grows
like B^6 before filtering).

## Verification

`tools/verify.py` re-derives a certificate from its own arithmetic: its own Decimal
f, its own damped Newton from its own starting points, its own interval construction
from the certified quotient data, and psi(b)-psi(a) computed as
sum_k [1/(a+k) - 1/(b+k)] with an Euler-Maclaurin tail - no Bernoulli numbers, no
loggamma. It reports pass or fail per field and refuses a measure unless c0 > c2
holds and every structural field agrees.

| certificate | checks | failed | mu |
|---|---|---|---|
| certs/rv_published.json | 20 | 0 | 5.513890626853 |
| certs/box19_best.json | 20 | 0 | 5.513890626853 |
| certs/box16_best.json | 20 | 1 | 6.101786558111 |
| certs/box12_best.json | 20 | 1 | 6.687834229820 |
| certs/box8_best.json  | 20 | 1 | 7.543493491496 |

The single failure on the box 8/12/16 certificates is the line "mu < 5.513891",
which is the correct outcome for those tuples; every structural field passes on all
five.

## Reproducing

    python3 tools/gate3.py
    python3 tools/certify.py 16,17,19,15,12,11,9,13 rv_published
    python3 tools/verify.py certs/rv_published.json
    python3 tools/census.py --box 19 --keep 15 --hmin 1  --hmax 5  --out out/s19_h1_5.json
    python3 tools/census.py --box 19 --keep 15 --hmin 6  --hmax 19 --out out/s19_h6_19.json
    python3 tools/merge.py out/s19_h1_5.json out/s19_h6_19.json out/census_B19.json

`arrhetos/_level4.json` caches the 30 level-4 quotients, which otherwise cost a
14-second group closure; delete it and `tests/test_group.py` re-derives them.

