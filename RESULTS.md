# Results

Every measure is computed with E = all 30 level-4 quotients, and is listed only
where c0 > c2 holds and the independent verifier passes on that tuple.

## The claim

**Within this family, in every box up to max 24, the optimum is the paper's tuple.**

* The minimum over every box is 5.513890627 - the published number - and it is
  attained only by tuples in the Phi-orbit of (16,17,19,15,12,11,9,13).
* Several *other* representatives of that same orbit sit just above it:
  5.517424330, 5.517928013, 5.518661580, 5.520666877.
* The best tuple from a **different** orbit is 5.520777555, first appearing at box
  24: (14,15,17,20,24,23,21,18). So the paper's tuple beats every tuple of every
  other orbit found by 0.006886928, and it beats the nearest value at all - another
  image of itself - by 0.003532297.

No finite box proves this for the family as a whole. The family is unbounded and
cost grows like B^6 before filtering, so what is established is a box-bounded
statement: for all sixteen integers in [1,24], nothing beats 5.513891.

## Per-box census

"measured" is one representative per Theta orbit, the number actually evaluated.
Failures are tuples with no stationary point in the required region, or c0 <= c2:
excluded, never reported as measures. Wall time is the sum of the shard runs.

| box B | measured | failures | c0 > c2 | best mu | best tuple | next distinct mu | wall |
|---|---|---|---|---|---|---|---|
| 8  | 2,166     | 0     | 643     | 7.543493491 | (5,6,6,8,7,8,6,6) | not measured | 8 s |
| 12 | 22,359    | 27    | 6,707   | 6.687834230 | (6,8,7,11,8,12,7,9) | not measured | 24 s |
| 16 | 121,468   | 388   | 36,844  | 6.101786558 | (7,9,8,11,13,13,12,11) | not measured | 114 s |
| 19 | 336,445   | 1,341 | 103,080 | 5.513890627 | (9,10,12,15,19,18,16,13) | 5.517424330 | 82 s |
| 20 | 456,325   | 2,069 | 139,354 | 5.513890627 | (10,11,12,14,19,16,17,13) | <= 5.517424330 | 113 s |
| 21 | 610,016   | 3,096 | 186,572 | 5.513890627 | (10,11,12,14,19,16,17,13) | <= 5.517424330 | 152 s |
| 22 | 804,639   | 4,379 | 245,780 | 5.513890627 | (9,10,12,15,19,18,16,13) | 5.517424330 | 203 s |
| 23 | 1,048,642 | 6,137 | 320,069 | 5.513890627 | (9,10,12,15,19,18,16,13) | 5.517424330 | 267 s |
| 24 | 1,351,442 | 8,552 | 412,228 | 5.513890627 | (9,10,12,15,19,18,16,13) | 5.517424330 | 349 s |

Boxes 20 and 21 were run before a truncation bug was fixed and were not re-run, so
their runner-up is a bound rather than a measurement. The bug and its correction are
described below; it cannot affect the minimum, because every shard always kept its
own best entries.

## Nothing beat 5.513891, in any box

Boxes 8, 12, 16, 19, 20, 21, 22, 23 and 24 all reach the same conclusion. From box
19 upward the best value is 5.513890627 and the runner-up is 5.517424330 - three
consecutive boxes (22, 23, 24) return the identical top two values, and boxes 23 and
24 add nothing new at all.

## Where it stops being worth running: measured, not felt

Measured cost per box (sum of shard wall times, one shard per command under a
120-second cap):

    B:   19    20    21    22    23    24
    s:   82   113   152   203   267   349
    measured tuples: 336k 456k 610k 805k 1.05M 1.35M

Cost multiplies by about 1.3 per box, which is the B^6 growth before filtering. A
single command holds about 100 s, so the shard count is ceil(cost/100): box 24 needs
4 shards, box 25 about 5 (projected ~460 s), box 26 about 6 (~600 s), box 30 about
17 (~1,700 s). Box 24 is the stopping point I would defend on the evidence: three
consecutive boxes returning the same top two values, at 349 s and 4 shards each.
Climbing further is affordable but buys no information about the optimum unless the
paper's tuple is beaten, and nothing suggests it will be.

## The optimum is one orbit, not a spike and not a ridge

Box 19: best 5.513890627, next distinct value 5.517424330, gap 0.003532297.

The reason the gap is small is that the runners-up are the paper's own tuple in
other guises. Of the top distinct values found in box 24, the first five
(5.513890627, 5.517424330, 5.517928013, 5.518661580, 5.520666877) are all in the
Phi-orbit of (16,17,19,15,12,11,9,13), verified by generating the orbit, which has
exactly 1920 elements. The first value from a different orbit is 5.520777555. So the
optimum is a single point, its nearest neighbours are images of itself, and the paper
chose the best representative of that orbit.

An earlier version of this file said the optimum was "isolated by more than a whole
unit of measure", quoting 6.687834230 as the box-19 runner-up. That was an artifact
of a truncation bug: shards kept the best 20 *entries*, so the twenty-plus images of
the paper's orbit sharing mu = 5.513890627 filled a shard's keep-list and hid every
other value. Shards now keep the best tuple per distinct mu value.

A second correction: mu is **not** invariant under Phi. The 1920 images of the
paper's tuple spread from 5.513890627 up past 6.2, and an earlier claim in the README
that Phi permutes the level-4 cosets was wrong - left multiplication sends a left
coset of Theta to a coset of a conjugate subgroup, since Theta is not normal in Phi.
mu *is* invariant under Theta, which is why the census measures one tuple per Theta
orbit and not per Phi orbit.

## Trend across box size

7.543493 (8) -> 6.687834 (12) -> 6.101787 (16) -> 5.513891 (19) -> 5.513891 (20,
21, 22, 23, 24).

The drop between 16 and 19 is the paper's tuple entering the box at max 19. From 19
upward the value is flat. The best value is not a continuous function of the box; it
is dominated by whether the paper's tuple is inside.

## What the census does not cover

* **Finite boxes only.** Every statement is "no tuple with all sixteen integers in
  [1,B]" for the B listed, up to 24. The family is not exhausted by any finite box.
* **This family only.** Rhin-Viola's triple integrals are one family that yields a
  measure for zeta(3). Nothing here says anything about other families, other
  integral constructions, or the true value of mu(zeta(3)).
* **Theorem 5.1's route only.** The measure is the one Theorem 5.1 yields from a
  tuple. A tuple could be arithmetically interesting without giving a better bound
  by this route.
* **Failures are excluded.** 0.3-0.6% of tuples have no stationary point in the
  required region or violate c0 > c2. They are counted and carry no measure. None
  could have been a better tuple without a different asymptotic argument.
* **E = all 30 quotients.** The measure is computed with the full level-4 set, which
  is weakly optimal for each fixed tuple (README, proposition). A different choice of
  E cannot lower any value, only raise it.

## Verified certificates

| certificate | tuple | checks | failed | mu |
|---|---|---|---|---|
| certs/rv_published.json | (16,17,19,15,12,11,9,13) | 20 | 0 | 5.513890626853 |
| certs/box24_best.json | (9,10,12,15,19,18,16,13) | 20 | 0 | 5.513890626853 |
| certs/box22_best.json | (9,10,12,15,19,18,16,13) | 20 | 0 | 5.513890626853 |
| certs/box20_best.json | (10,11,12,14,19,16,17,13) | 20 | 0 | 5.513890626853 |
| certs/box19_best.json | (10,11,12,14,19,16,17,13) | 20 | 0 | 5.513890626853 |
| certs/box16_best.json | (7,9,8,11,13,13,12,11) | 20 | 1 | 6.101786558111 |
| certs/box12_best.json | (6,8,7,11,8,12,7,9) | 20 | 1 | 6.687834229820 |
| certs/box8_best.json | (5,6,6,8,7,8,6,6) | 20 | 1 | 7.543493491496 |

Boxes 19, 22, 23 and 24 share a best tuple with box 22's certificate, so one
verified certificate covers all four. The single failure on the box 8/12/16
certificates is the line "mu < 5.513891", which is the correct outcome for those
tuples; every structural field passes on all eight.
