# Erratum to `WRITEUP-g11.md` (Erdős Problem 653, g(11) = 9)

Date: 21 December 2026. `WRITEUP-g11.md` is left unchanged because it is under review; this file corrects one
statement in its §5.

## What was wrong

The search programs `code/real11.js` and `code/real12.js` used a faulty pseudo-random generator: a linear
congruential step `seed * 1103515245 + 12345` computed in double precision. The product exceeds 2^53, loses its low
bits, and the sequence falls into short cycles.

In those two programs the generator was used only to draw the random starting points of Newton's method. The
enumeration of the viewer z and of the triples of equidistance conditions was deterministic and complete. So the
programs did what §5 says, but with far less variety in the starting points than intended.

## What is not affected

**g(11) = 9 is not affected.** The theorem does not depend on how the configuration was found. The upper bound is
the two-centre argument, and the lower bound is the explicit 11-point configuration, whose 55 squared distances
are computed exactly in the basis {1, √3, √11, √33} by `verificar.py` and were recomputed independently by a
reviewer with separate exact arithmetic. Neither check uses the search programs or any random numbers.

## What is affected

§5 of `WRITEUP-g11.md` says that for n = 12 and n = 13 "about 37,000 parameter solutions … were examined" and none
gives n − 2 values. That count is accurate, but because of the faulty generator the search behind it was weaker
than that sentence suggests. It was already labelled evidence, not proof; it should be read as weaker evidence
than stated.

## The repeated search

`code/realgen.js` replaces both programs. It uses a sound generator (mulberry32), samples the viewer and the
equidistance conditions at random, and solves for the parameters by Newton's method as before. It was validated
first: in 40 seconds it recovers configurations with 8 values for n = 10 and with 9 values for n = 11.

Run for n = 12 and n = 13 (12 processes, 520 seconds each): 1.65·10^8 attempts, **254,094 distinct parameter
solutions examined, tangency points included. The best found is 9 values for n = 12 and 10 values for n = 13.**
No configuration with n − 2 values.

So the conclusion of §5 stands, on a sounder footing: 9 ≤ g(12) ≤ 10 and 10 ≤ g(13) ≤ 11, with numerical evidence
pointing to g(12) = 9 and g(13) = 10. This remains evidence, not a proof: random-start Newton can miss solutions,
and no upper bound below n − 2 has been proved for these n.

The same program, with four parameters (a point with R = 2 and a point with R = 4), found at most 11 values for
n = 16 and n = 17, where 13 and 14 would be needed for new exact values. Nothing is claimed there.

## Who found it

The fault was found by the same AI that wrote the programs (Claude Fable 5.2, in Claude Code), while validating
the generalised search: a run that should have produced thousands of distinct solutions produced three.
