# Erdős #626: girth against chromatic number, closer bounds on both sides

**Status: partial result.** Whether the limit exists stays open. Logarithms are natural.

For $k\ge4$ let $g_k(n)$ be the largest $m$ such that some graph on $n$ vertices has chromatic number $k$ and no cycle of length $\le m$. The question is whether $g_k(n)/\log n$ converges. The bounds quoted for the problem are

$$\Bigl(\frac1{4\log k}-o(1)\Bigr)\log n\le g_k(n)\le\frac{2\log n}{\log(k-2)}+1$$

(Kostochka 1988; Erdős 1959). The working report of erdosproblemaday.com has the lower constant $2/(3\log Q_k)=(1+o(1))/(3\log k)$, where $Q_k$ is a power of two. A better lower constant is in slides by Treviño (joint work with Bath and Li, INTEGERS 2013): they state $N_k(m)<(k-1)^{2m+1}$ for the least order $N_k(m)$ of a $k$-chromatic graph with girth $>m$, and credit it to Erdős (1959). That is $\liminf g_k(n)/\log n\ge1/(2\log(k-1))$. We have only the slides, with a sketch of the proof, and take it as the bound to beat.

## Result

Put

$$c_k=\frac{2\log(k-1)}{\log\frac{k-1}{k-2}},\qquad \theta_k=c_k-\lfloor c_k\rfloor,\qquad \nu_k=c_k-1+\frac{\theta_k(1-\theta_k)}{c_k},$$

$$\alpha_k=\frac{2(k-1)}{(k+1)(k-2)},\qquad \Lambda_k=(k-2)^{\alpha_k}(k-1)^{1-\alpha_k}.$$

**Theorem.** For every fixed $k\ge4$,

$$\frac1{\log\nu_k}\ \le\ \liminf_{n\to\infty}\frac{g_k(n)}{\log n}\ \le\ \limsup_{n\to\infty}\frac{g_k(n)}{\log n}\ \le\ \frac2{\log\Lambda_k}.$$

Here $\nu_k<c_k<(2k-3)\log(k-1)$ and $\Lambda_k>k-2$. Both bounds are strictly better than the ones above for every $k\ge4$.

| $k$ | $1/(4\log k)$ | site report | $1/(2\log(k-1))$ | **new lower** | **new upper** | $2/\log(k-2)$ |
|---|---|---|---|---|---|---|
| 4 | 0.1803 | 0.2404 | 0.4551 | **0.6684** | **2.3383** | 2.8854 |
| 5 | 0.1553 | 0.1602 | 0.3606 | **0.4631** | **1.5893** | 1.8205 |
| 6 | 0.1395 | 0.1602 | 0.3106 | **0.3848** | **1.3075** | 1.4427 |
| 7 | 0.1284 | 0.1373 | 0.2790 | **0.3416** | **1.1514** | 1.2427 |
| 10 | 0.1085 | 0.1202 | 0.2275 | **0.2783** | **0.9204** | 0.9618 |

(Lower constants are rounded down, upper constants up.)

As $k\to\infty$ the lower constant is $(1+o(1))/\log k$: twice the best earlier one we found, $1/(2\log(k-1))$, and four times Kostochka's. The upper constant improves for each fixed $k$ but keeps the leading term $2/\log k$. The ratio of the upper to the lower constant is therefore at most $2+o(1)$; it was $4+o(1)$. For $k=4$ it goes from 6.3 to 3.5.

In terms of $N_k(m)$, the least order of a $k$-chromatic graph of girth $>m$: $\Lambda_k^{1/2}\le\liminf N_k(m)^{1/m}\le\limsup N_k(m)^{1/m}\le\nu_k$. For $k=4$ the two ends are $1.533$ and $4.464$; the earlier bounds give $1.414$ and $9$.

## 1. Upper bound

**Lemma 1.** Let $G$ have minimum degree at least 2, $e$ edges and girth greater than $2r$. Put $\log\Lambda(G)=\frac1{2e}\sum_v d_v\log(d_v-1)$. Then $|V(G)|\ge\Lambda(G)^r$.

*Proof* (the entropy argument behind the Alon–Hoory–Linial bound). Take a uniformly random arc $(u,v)$ and continue it for $r$ steps, each time to a uniformly random neighbour of the current vertex other than the one just left. The uniform distribution on arcs is stationary: an arc $(v,w)$ has $d_v-1$ predecessors $(u,v)$, and each moves to it with probability $1/(d_v-1)$. Hence, given the first arc, the entropy of the walk is $r\,\mathbb E\log(d_{\rm head}-1)=r\log\Lambda(G)$. It is also at most $\mathbb E\log N_r(u,v)$, where $N_r(u,v)$ counts the continuations. Two different continuations of $(u,v)$ cannot end at the same vertex: after removing their common beginning and their common end, they would close a non-backtracking walk of length at most $2r$, which contains a cycle of length at most $2r$. So $N_r(u,v)\le|V(G)|$. $\square$

**Lemma 2.** Let $G$ be $k$-critical on $N$ vertices. Then $\log\Lambda(G)\ge\log\Lambda_k-\varepsilon_k(N)$, with $\varepsilon_k(N)\to0$ as $N\to\infty$.

*Proof.* All degrees are at least $k-1$. By Kostochka and Yancey (2014), the average degree satisfies
$$d\ \ge\ \frac{(k+1)(k-2)}{k-1}-\frac{k(k-3)}{(k-1)N}\ =\ d_k-O_k(1/N),\qquad d_k:=k-\frac2{k-1}\in[k-1,k].$$
The function $f(x)=x\log(x-1)$ is convex for $x\ge2$. Let $L$ be the piecewise linear function that equals $f$ at the integers $\ge2$. It is convex. The degrees are integers, so $\frac1N\sum_vf(d_v)=\frac1N\sum_vL(d_v)\ge L(d)$ by Jensen and $\log\Lambda(G)\ge L(d)/d$. Since $L$ is convex, nondecreasing and $L(2)=0$, we have $L(d)\le(d-2)L'(d)\le dL'(d)$, so $L(d)/d$ is nondecreasing. It is continuous too, so $\log\Lambda(G)\ge L(d_k)/d_k-o(1)$. Finally $d_k$ is the mean of $k-1$ and $k$ with weights $\frac2{k-1}$ and $\frac{k-3}{k-1}$, which gives
$$\frac{L(d_k)}{d_k}=\frac{\frac2{k-1}(k-1)\log(k-2)+\frac{k-3}{k-1}\,k\log(k-1)}{d_k}=\log\Lambda_k.\qquad\square$$

*Proof of the upper bound.* Let $m=g_k(n)$ and $r=\lfloor m/2\rfloor$. We may assume $m\to\infty$ along the sequence considered. Take a $k$-chromatic graph on $n$ vertices with girth $>m$ and a $k$-critical subgraph $H$ of it, of order $N\le n$. Its girth exceeds $2r$, and $N\ge\Lambda(H)^r\ge(k-2)^r\to\infty$. By Lemmas 1 and 2, $(\log\Lambda_k-o(1))\,r\le\log N\le\log n$. As $m\le2r+1$, the bound follows. $\square$

## 2. Lower bound

Put $q=k-1$. Fix integers $\delta\ge2$ and a degree sequence on $n$ vertices with all degrees in $\{\delta,\delta+1\}$ and even sum $S$. Give each vertex as many points as its degree and take a uniformly random perfect matching of the $S$ points. This is the configuration model; it gives a multigraph $G$ with $S/2$ edges.

**Lemma 3.** For a fixed map $V(G)\to\{1,\dots,q\}$ and $0\le t\le S/2$,
$$\Pr(\text{at most }t\text{ edges are monochromatic})\le(S+1)^q\,\Pr\bigl(\mathrm{Bin}(S/2,1/q)\le t\bigr).$$

*Proof.* Let $S_a$ be the number of points of colour $a$ and $p_a=S_a/S$. Colour $S$ slots, grouped into $S/2$ pairs, independently with law $p$. Conditioned on colour $a$ appearing exactly $S_a$ times for all $a$, the colouring of the slots is a uniformly random arrangement, so the number of monochromatic pairs is distributed as the number of monochromatic edges of $G$. The conditioning event has probability at least $(S+1)^{-q}$, because it is the most likely of at most $(S+1)^{q}$ outcomes of a multinomial. Without conditioning, the number of monochromatic pairs is $\mathrm{Bin}(S/2,\sum p_a^2)$, and $\sum p_a^2\ge1/q$. $\square$

**Lemma 4.** Let $\nu=\frac1S\sum_vd_v(d_v-1)$. For $2i\le S$ the expected number of $i$-cycles of $G$ (loops for $i=1$, double edges for $i=2$) is at most $\frac{\nu^i}{2i}\prod_{j=1}^i\frac S{S-2j+1}$.

*Proof.* An $i$-cycle comes from a sequence of $i$ distinct vertices with an ordered pair of distinct points at each, up to the $2i$ rotations and reflections. So there are at most $\frac1{2i}(\sum_vd_v(d_v-1))^i$ candidate sets of $i$ edges, and each is present with probability $\prod_{j=1}^i(S-2j+1)^{-1}$. $\square$

*Proof of the lower bound.* Take a rational number $c>c_k$ close to $c_k$ with $\lfloor c\rfloor=\lfloor c_k\rfloor=\delta$, and let the average degree be $c$, using only the degrees $\delta$ and $\delta+1$ (possible for all $n$ in some arithmetic progression, with even sum $S=cn$). With $\theta=c-\delta$,
$$\nu=\frac{(1-\theta)\delta(\delta-1)+\theta(\delta+1)\delta}{c}=c-1+\frac{\theta(1-\theta)}c,$$
which tends to $\nu_k$ as $c\to c_k$. Fix $\varepsilon>0$ and let $m=\lfloor(1-\varepsilon)\log n/\log\nu\rfloor$. The products in Lemma 4 are $1+o(1)$ for $i\le m$, so the expected number of cycles of length at most $m$ is $O(\nu^m)=O(n^{1-\varepsilon})$. By Markov, with probability at least $1/2$ there are at most $X=O(n^{1-\varepsilon})$ of them.

Suppose that deleting one vertex from each of these cycles leaves a $q$-colourable graph. Colour the deleted vertices arbitrarily. This gives a map $V(G)\to\{1,\dots,q\}$ with at most $(\delta+1)X=o(n)$ monochromatic edges. By Lemma 3, a union bound over the $q^n$ maps, and the Chernoff bound, the probability that such a map exists is at most
$$q^n(S+1)^q\Bigl(1-\frac1q+o(1)\Bigr)^{cn/2}=\exp\Bigl(n\Bigl[\log q-\frac c2\log\frac q{q-1}+o(1)\Bigr]\Bigr)\to0,$$
because $c>c_k$. So for large $n$ in the progression some $G$ has at most $X$ short cycles and no such map. After the deletions it is a simple graph (loops and double edges were among the cycles deleted, as $m\ge2$) with girth $>m$ and chromatic number at least $k$. Delete further vertices one at a time until the chromatic number is exactly $k$; each deletion lowers it by at most 1. Add isolated vertices to reach any prescribed order at least $n$. Since the progression has bounded gaps, $\liminf g_k(n)/\log n\ge(1-\varepsilon)/\log\nu$. Let $\varepsilon\to0$ and $c\to c_k$. $\square$

**The comparisons.** The condition that the mean degree exceeds $c_k$, or $(2k-3)\log(k-1)$, is the classical first-moment threshold for non-$(k-1)$-colourability of random regular graphs (Molloy and Reed 1992; quoted by Kemkes, Pérez-Giménez and Wormald, arXiv:0812.2937). From $\log\frac q{q-1}=2\,\mathrm{artanh}\frac1{2q-1}>\frac2{2q-1}$ we get $c_k<(2k-3)\log(k-1)$. Also $c_k-\nu_k=1-\theta_k(1-\theta_k)/c_k>0$. That $\nu_k<(k-1)^2<k^4$ and $\nu_k<Q_k^{3/2}$ for $k\ge4$ follows for $k>200$ from $c_k<2k\log k$ and $Q_k>4(k-2)^2-3$, and for $k\le200$ from the program. $\Lambda_k>k-2$ because $\alpha_k<1$ for $k\ge4$.

## 3. Explicit orders

The union bound in Section 2 works for concrete $n$. The program certifies, for example, 4-chromatic graphs with girth $>10$ on $4\cdot10^{8}$ vertices, girth $>20$ on $1.6\cdot10^{15}$ and girth $>100$ on $2\cdot10^{67}$. For comparison, $(k-1)^{2m+1}$ is $1.0\cdot10^{10}$, $3.6\cdot10^{19}$ and $8.0\cdot10^{95}$ in these cases. These graphs are shown to exist; they are not constructed. For very small girth the explicit graphs in the literature are far smaller (66 vertices for girth 6).

## 4. Where this stops

* Degree sequences with mean $c$ have $\nu\ge c-1+\theta(1-\theta)/c$, with equality for the two consecutive degrees used here. So $\nu_k$ is the best this plain first moment over all colourings can give. A better non-colourability threshold for sparse random graphs would improve it, and for three colours such thresholds are known in $G(n,p)$.
* For large $k$, Kostochka and Stiebitz (2000) prove that a triangle-free $k$-critical graph has average degree at least $2k-o(k)$. With Lemma 1 this replaces $\Lambda_k$ by $(2-o(1))k$, without changing the leading term $2/\log k$. They also note that $k$-critical graphs of arbitrary girth with average degree at most $2(k-2)$ exist, so average degree alone gives nothing essentially better.
* The remaining factor 2 is the usual gap between the Moore bound and random graphs, also open for regular graphs without any condition on the chromatic number (apart from the $4/3$ of Ramanujan graphs, which are bipartite in that case).

## 5. What is known, what is new, what was checked

*Known:* the quoted bounds, including $1/(2\log(k-1))$; the first-moment colouring threshold; the theorem of Kostochka and Yancey, used as published; the entropy form of the Moore bound; the configuration model and the deletion method. Exoo and Goedgebeur (2019) write that for larger girth the best known asymptotic lower bound on the order appears to be the Moore bound with minimum degree $k-1$, which is what $\Lambda_k$ improves.

*New, as far as we could find:* the statement with the constants $1/\log\nu_k$ and $2/\log\Lambda_k$. The upper bound is the part we are most confident is new. The ingredients of the lower bound are standard and a specialist may regard it as folklore; we found no source that states a constant better than $1/(2\log(k-1))$. Two Lean proofs of Kostochka's bound (repositories ChironTheCentaur/formal-conjectures-proofs and lefttosolve2/open-math-agents) use the same sparse random graph with deletion and implicitly give $1/\log(5k^2)$ and $1/\log(24(k-1)^2)$. *Not read:* Kostochka (1988, in Russian), whose bound we take from the literature on the problem; Bollobás (1978), whose abstract discusses the growth of the maximal girth of a $k$-chromatic graph of order $n$ and could contain a constant; the monographs of Bollobás and of Jensen and Toft.

*Checked:* `python3 verify_626.py` (standard library, about ten seconds) recomputes the constants for $4\le k\le200$, tests Lemma 1 on 302 graphs, Lemma 2 on all labelled 4- and 5-critical graphs with at most 6 vertices, Lemmas 3 and 4 by exact enumeration of all matchings of up to 10 points, and evaluates the union bound of Section 3 with 60 digits. The theorem is proved by hand and uses the program only for the comparison of constants with $k\le200$ and for Section 3.

## References

* N. Alon, S. Hoory, N. Linial, *The Moore bound for irregular graphs*, Graphs Combin. 18 (2002).
* B. Bollobás, *Chromatic number, girth and maximal degree*, Discrete Math. 24 (1978), 311–314. Abstract only.
* P. Erdős, *Graph theory and probability*, Canad. J. Math. 11 (1959).
* G. Exoo, J. Goedgebeur, *Bounds for the smallest k-chromatic graphs of given girth*, DMTCS 21:3 (2019), #9; arXiv:1805.06713.
* A. V. Kostochka, *Upper bounds on the chromatic number of graphs*, Trudy Inst. Mat. (Novosibirsk) 10 (1988).
* A. V. Kostochka, M. Stiebitz, *On the number of edges in colour-critical graphs and hypergraphs*, Combinatorica 20 (2000).
* A. V. Kostochka, M. Yancey, *Ore's conjecture on color-critical graphs is almost true*, J. Combin. Theory Ser. B 109 (2014).
* M. Molloy, B. Reed, *The chromatic number of sparse random graphs*, Master's thesis, University of Waterloo (1992); cited through arXiv:0812.2937.
* E. Treviño (with D. Bath and Z. Li), *Bounds on graphs with high girth and high chromatic number*, slides, INTEGERS 2013, https://campus.lakeforest.edu/trevino/Integers2013.pdf
* erdosproblemaday.com, working report on #626 (27 July 2026).
