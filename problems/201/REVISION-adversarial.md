# Adversarial review of #201 (22 December 2026)

By a separate Claude subagent that had the write-up and the code, with its own programs (python-sat). It is not a human review.

**Verdict:** no fatal or major objection; all statements judged correct as written.

What it checked: every step of the proofs, including empty classes, s = 0, r = 0, p = 2 and x near 2p. Exact τ of the Theorem 1 sets for k = 3..9 (all x)
and k = 10, 11, 12 (x ≤ 7). R_p(N) for p ≤ 7 in the full range and p = 11 for N ≤ 60. Corollary 4(b) for odd k ≤ 29 and (c) for k ≤ 40.
The witnesses and both rows of the table. About 890,000 hill-climbing evaluations against Theorem 2 for p = 3, 5, 7: no violation.
The search routine of `verify.py` against its own on 6,000 sets.

Minor objections and what was done:
1. The p = 3 loop skipped the full 12-element set: fixed.
2. Only random sets were used for p = 5, 7: near-extremal sets added.
3. "About half of the range" is only asymptotic: replaced by the proportion (p−2)/(2p).
4. The hypothesis τ ≤ 2p in the claim of Theorem 2 was not needed: removed, and the last step reworded.
5. The sharp results need k prime: now said at the start.
6. For composite k the Theorem 1 sets can have τ > x (k = 6, x = 6: τ = 8). Consistent with the statement (τ ≥ x); not added to the text.
7. For p = 3 Corollary 5 gives known values: now said.
8. Infinitely many pairs (k,N), finitely many N for each k: now said.
9. Status notes written before the review: checked against it.

Open: Riddell's 1969 paper was not available, so priority was checked only against the 1974 paper's description of it.
The edits above were made after the review and were not reviewed again.
