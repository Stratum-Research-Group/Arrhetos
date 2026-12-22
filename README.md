# Arrhetos — census harness for the Rhin–Viola family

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

## The open question: how E is chosen

E need not be chosen per tuple. Section 5 derives, for **each** level-4 quotient,
a valid inequality (5.12) and a valid pair (5.13); Omega_E is the union over the
quotients in E. So Omega_E ⊆ Omega_F for any E ⊆ F, hence c2(E) ≥ c2(F) and
mu(E) ≥ mu(F): taking all 30 level-4 quotients is valid for every tuple and weakly
better than any subset. It also makes Omega_F invariant under all of Phi, because
Phi permutes the 30 level-4 cosets among themselves, so mu becomes exactly
Phi-invariant instead of only up to the choice of E.

For the paper's own tuple, E = all 30 and E = their 15 give the *identical*
Omega_E and Omega'_E, so nothing is lost and their 15 were simply sufficient there.

The pairing of a quotient's four numerator and four denominator integers into two
sum-matched pairs is not a choice either: the matching is an identity in the
symbols (it follows from h+m = k+r and j+q = l+s), so it is computed once per
quotient and is tuple-independent. 72 pairings across the 30 quotients.

## Census results (all boxes complete)

| box B | tuples in box | Theta-canonical | stationary-point failures | c0 > c2 | best mu | best tuple |
|---|---|---|---|---|---|---|
| 8  | 30,272    | 2,166   | 0   | 643   | 7.543493491 | (5,6,6,8,7,8,6,6) |
| 12 | 337,552   | 22,359  | 27  | 6,707 | 6.687834230 | (6,8,7,11,8,12,7,9) |
| 16 | 1,882,368 | 121,468 | 388 | 36,844 | 6.101786558 | (7,9,8,11,13,13,12,11) |

"tuples in box" counts every tuple with all sixteen integers in [1,B]; only one
representative per Theta orbit is measured (I is invariant under Theta, |Theta| = 16).
"stationary-point failures" are tuples where no stationary point was found in the
required region, or where c0 ≤ c2; they are excluded, not counted as measures.

No tuple in any completed box beats 5.513891. The best mu falls steadily as the
box grows (7.54 → 6.69 → 6.10), and the paper's tuple has max 19, so box 19 is the
box that contains it; a full box-19 pass did not finish in this run (enumeration
cost: 19^6 ≈ 47M inner iterations before filtering).

## Verification

`tools/verify.py` re-derives a certificate from its own arithmetic: its own
Decimal f, its own damped Newton from its own starting points, its own interval
construction from the certified quotient data, and psi(b)−psi(a) computed as
sum_k [1/(a+k) − 1/(b+k)] with an Euler–Maclaurin tail — no Bernoulli numbers, no
loggamma. It reports pass or fail per field and refuses to treat a measure as
valid unless c0 > c2 holds and every structural field agrees.

    certs/rv_published.json   20 checks, 0 failed, mu = 5.513890626853
    certs/box16_best.json     20 checks, 1 failed — only "mu < 5.513891", as it should
