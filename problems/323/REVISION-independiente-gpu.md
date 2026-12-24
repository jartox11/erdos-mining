# Erdős problem 323 — numerical check of the GPU tables (10^13 to 10^15)

This file records the second numerical review, for the range that the first review
(`REVISION-independiente.md`) did not cover: the tables produced on the GPU above 10^13.

**How this report was produced.** A separate AI agent, which did not read the GPU sources, wrote
the helper `revision_independiente_323_gpu.py` and recomputed block counts with the independent
program of the first review (`revision_independiente_323.py`: sorted sets of partial sums, no
bitmap, no enumeration of tuples). The machine it was running on had to be released before the
agent wrote its report, so the computation was stopped at a resumable point and **this summary was
compiled by the author's session from the agent's output files**, which are kept in `review_gpu/`.
The comparison itself can be repeated without computing anything: `python compare_blocks_323.py`
reads the recomputed counts and the GPU tables and prints the number of differences. The author's
sessions later ran the same program, unchanged, on what the agent had left undone (24 Dec 2026): the
remaining blocks of `g14_55`, 693 more blocks of `g15_77`, and the samples of `g15_66` and `g15_55`.
What was not recomputed is stated in the last section.

A block is the set of integers (x − s, x] between two consecutive lines of a table (s = 10^10 for
the tables to 10^14 and 10^15, s = 10^9 for those to 10^13); its count is the difference of the two
lines.

## Result

**111,622 blocks recomputed, 0 differences** (98,744 by the agent, 12,878 by the author's sessions).

| table | range checked | blocks recomputed | differences |
|---|---|---|---|
| `g14_43`, `g14_53`, `g14_54`, `g14_63`, `g14_64`, `g14_65`, `g14_76` | (10^13, 10^14], complete | 9,000 each | 0 |
| `g14_66`, `g14_77`, `g14_88` | (10^13, 10^14], complete | 9,000 each | 0 |
| `g14_55` | (10^13, 10^14], complete | 9,000: 2,817 by the agent (three pseudo-random samples of 300, 1000 and 1000 blocks with seeds 32355, 32356, 32357, the last block, and a contiguous run from 10^13 that was interrupted), 6,183 by the author's session | 0 |
| `g15_88` | (10^14, 10^15], sample | 3,290 of 90,000 (seeds 1588 and 2588, and the last block) | 0 |
| `g15_77` | (10^14, 10^15], sample | 3,296 of 90,000 (seeds 1577 and 2577, and the last block): 2,603 by the agent, 693 by the author's session | 0 |
| `g15_66` | (10^14, 10^15], sample | 3,001 of 90,000 (seed 1566, and the last block), by the author's session | 0 |
| `g15_55` | (10^14, 10^15], sample | 3,001 of 90,000 (seed 1555, and the last block), by the author's session | 0 |
| `g13_33`, `g13_44` | (10^12, 10^13], sample | 13 and 21 of 9,000 | 0 |

For the eleven complete tables the recomputation is contiguous from x = 10^13, where the value is the
one of the CPU table already recomputed in full by the first review; so every cumulative value
f(x) of those tables up to 10^14 is confirmed, not only the block counts.

Further checks, all without difference (by the agent unless stated otherwise):

- **Number of tuples T** (trailer of each file), recomputed with the exact tuple counter of the
  independent program: equal for the 11 tables to 10^14, for `g13_33`, `g13_44` and for `g15_88`,
  `g15_77`, `g15_66`, `g15_55` (`review_gpu/tuples_check.txt` and `review_gpu/logs/check_g15_55.txt`; the
  last two were run by the author's sessions).
- **Second decomposition**: the complete range (10^13, 10^14] of (5,3) and (6,3), and 7,332 of
  the 9,000 blocks of (6,4), were recomputed a second time with the other decomposition of the
  independent program (pivot instead of split); with split instead of pivot, 61 pseudo-random
  blocks each for (6,5), (7,6), (8,8), 41 for (7,7) and 17 for (6,6). No difference.
  (Logs of these runs and of the samples: `review_gpu/logs/`.)
- **Three-way spot checks** of single windows at the top of the 10^15 range for (7,7) and (8,8):
  pivot, split and a counter using Python integers only give the same count.
- **Internal consistency** of every GPU file (x runs over the multiples of the step, f is
  non-decreasing with increments at most the step, the last line equals the trailer) and agreement
  of all tables of the same (k,m) at their common x (`g15` against `g14`: 10,000 lines; against
  `g13` and the CPU tables: 1,000 lines).
- **Sensitivity to an off-by-one at a block border** (`review_gpu/borders.txt`): for each table to
  10^14 the borders x = j·10^10 where exactly one of x, x + 1 is representable were counted (for
  instance 103 of 9,000 for (5,4), 36 for (5,3), 12 for (7,7), 11 for (6,6)); the blocks on both
  sides of all of them agree.

## Not done

- The 10^15 tables are checked above 10^14 by sampling only (3.3 % to 3.7 % of the blocks); the other
  blocks were not recomputed. The 10^15 tables agree with the 10^14 tables of the other GPU program on their 10,000 common lines.
- `g13_33` and `g13_44` above 10^12: a few blocks only (these two tables are checks against OEIS,
  not results of this work).
- The agent's own description of its work is missing, since it was stopped before writing it.
