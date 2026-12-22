# Results

Every measure below is computed with E = all 30 level-4 quotients, and is listed
only where c0 > c2 holds and the independent verifier passes on that tuple.

## Per-box census

"in box" counts every valid tuple with all sixteen integers in [1,B]; "measured" is
one representative per Theta orbit, the number actually evaluated. Failures are
tuples with no stationary point in the required region, or c0 <= c2: excluded, never
reported as measures.

| box B | in box | measured | failures | c0 > c2 | best mu | best tuple | next distinct mu |
|---|---|---|---|---|---|---|---|
| 8  | 30,272    | 2,166   | 0     | 643     | 7.543493491 | (5,6,6,8,7,8,6,6) | not measured |
| 12 | 337,552   | 22,359  | 27    | 6,707   | 6.687834230 | (6,8,7,11,8,12,7,9) | not measured |
| 16 | 1,882,368 | 121,468 | 388   | 36,844  | 6.101786558 | (7,9,8,11,13,13,12,11) | not measured |
| 19 | 5,263,561 | 336,445 | 1,341 | 103,080 | 5.513890627 | (9,10,12,15,19,18,16,13) | 5.517424330 |
| 20 | —         | 456,325 | 2,069 | 139,354 | 5.513890627 | (10,11,12,14,19,16,17,13) | <= 5.517424330 |
| 21 | —         | 610,016 | 3,096 | 186,572 | 5.513890627 | (10,11,12,14,19,16,17,13) | <= 5.517424330 |
| 22 | —         | 804,639 | 4,379 | 245,780 | 5.513890627 | (9,10,12,15,19,18,16,13) | 5.517424330 |

The box-20 and box-21 second values are marked as bounds, not measurements: those
two boxes were run before a truncation bug was fixed (see below) and were not re-run.

## Nothing beat 5.513891, in any box

Boxes 8, 12, 16, 19, 20, 21 and 22 all have the same conclusion. The best value in
each of boxes 19 to 22 is 5.513890627, the published number to fifteen digits.

## The optimum is one representative of one orbit, not an isolated spike

Box 19: best 5.513890627, next distinct value 5.517424330. Gap 0.003532297.

That gap is small, and the reason matters. The tuple at 5.517424330,
(11,12,15,14,16,17,12,15), is in the Phi-orbit of the paper's own
(16,17,19,15,12,11,9,13) - checked directly by generating the orbit, which has
exactly 1920 elements. The same holds for the two box-19/22 optima
(9,10,12,15,19,18,16,13) and (10,11,12,14,19,16,17,13). So:

* the family's optimum at these boxes is a single point;
* the tuples just above it are other representatives of the *same* orbit, not a
  ridge of independent tuples;
* no representative of any other orbit in any box up to 22 comes below
  5.517424330.

An earlier version of this file called the optimum "isolated by more than a whole
unit of measure", quoting 6.687834230 as the box-19 runner-up. That was an artifact
of a truncation bug: shards kept the best 20 *entries*, so the twenty-plus images of
the paper's orbit that share mu = 5.513890627 filled a shard's list and hid every
other value. Shards now keep the best tuple per distinct mu value. The corrected
box-19 runner-up is 5.517424330.

Related, and also corrected: mu is NOT invariant under Phi. The 1920 images of the
paper's tuple spread from 5.513890627 up past 6.2. mu is invariant under Theta,
which is why the census measures one tuple per Theta orbit. See the proposition
section of the README.

## Trend across box size

7.543493 (8) -> 6.687834 (12) -> 6.101787 (16) -> 5.513891 (19) -> 5.513891 (20,
21, 22).

The drop between 16 and 19 is the paper's tuple entering the box at max 19. From 19
to 22 the value is flat: nothing new appears. The best value is not a continuous
function of the box; it is dominated by whether the paper's tuple (and its orbit) is
inside.

## What the census does not cover

* **Finite boxes only.** Every statement is "no tuple with all sixteen integers in
  [1,B]" for the B listed. The family is not exhausted by any finite box, and cost
  grows like B^6 before filtering: box 22 already needed 3 shards and ~200 s. A
  box-23 pass is possible but is not evidence about the family as a whole.
* **This family only.** Rhin-Viola's triple integrals are one family that yields a
  measure for zeta(3). Nothing here says anything about other families, other
  integral constructions, or the true value of mu(zeta(3)). The claim is only that
  within this family, in these boxes, 5.513891 stands.
* **Theorem 5.1's route only.** The measure is the one Theorem 5.1 yields from a
  tuple. A tuple could be arithmetically interesting without giving a better bound
  by this route.
* **Failures are excluded.** 0.3-0.5% of tuples have no stationary point in the
  required region or violate c0 > c2. They are counted in the table and carry no
  measure. None of them could have been a better tuple without a different
  asymptotic argument.

## Verified certificates

| certificate | tuple | checks | failed | mu |
|---|---|---|---|---|
| certs/rv_published.json | (16,17,19,15,12,11,9,13) | 20 | 0 | 5.513890626853 |
| certs/box22_best.json | (9,10,12,15,19,18,16,13) | 20 | 0 | 5.513890626853 |
| certs/box20_best.json | (10,11,12,14,19,16,17,13) | 20 | 0 | 5.513890626853 |
| certs/box19_best.json | (10,11,12,14,19,16,17,13) | 20 | 0 | 5.513890626853 |
| certs/box16_best.json | (7,9,8,11,13,13,12,11) | 20 | 1 | 6.101786558111 |
| certs/box12_best.json | (6,8,7,11,8,12,7,9) | 20 | 1 | 6.687834229820 |
| certs/box8_best.json | (5,6,6,8,7,8,6,6) | 20 | 1 | 7.543493491496 |

The single failure on the box 8/12/16 certificates is the line "mu < 5.513891",
which is the correct outcome for those tuples. Every structural field passes on all
seven.
