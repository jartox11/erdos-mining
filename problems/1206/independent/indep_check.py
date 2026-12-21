"""Independent checker for Erdos #1206 data (cube-Sidon sets), written from the
specification only.  Standard library only.

  python -X utf8 indep_check.py            -> check everything, write results.json
"""
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)


class Bad(Exception):
    pass


def is_int(x):
    return type(x) is int  # excludes bool and float


def no_dup_pairs(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise Bad("duplicate JSON key %r" % (k,))
        d[k] = v
    return d


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=no_dup_pairs)


# ---------------------------------------------------------------- quadruples
_QCACHE = {}


def quadruples(N):
    """Sorted list of all quadruples for N, as sorted 4-tuples.
    Enumerates a<=b (so a=b is allowed, as in the definition) and asserts the
    four numbers are distinct (the quoted theorem, re-verified for this N)."""
    if N in _QCACHE:
        return _QCACHE[N]
    by_sum = {}
    cubes = [i ** 3 for i in range(N + 1)]
    for a in range(1, N + 1):
        ca = cubes[a]
        for b in range(a, N + 1):
            by_sum.setdefault(ca + cubes[b], []).append((a, b))
    out = set()
    for prs in by_sum.values():
        if len(prs) > 1:
            for i in range(len(prs)):
                for j in range(i + 1, len(prs)):
                    q = tuple(sorted(prs[i] + prs[j]))
                    if len(set(q)) != 4:
                        raise AssertionError("non-distinct quadruple %r" % (q,))
                    out.add(q)
    E = sorted(out)
    _QCACHE[N] = E
    return E


# ------------------------------------------------------------------ witnesses
def check_witness_obj(obj, N_expected=None):
    """Returns |S|; raises Bad."""
    if not isinstance(obj, dict):
        raise Bad("not an object")
    N = obj.get("N")
    H = obj.get("hitting_set")
    if not is_int(N) or N < 1:
        raise Bad("bad N")
    if N_expected is not None and N != N_expected:
        raise Bad("N field %r != file name %r" % (N, N_expected))
    if not isinstance(H, list) or not all(is_int(h) for h in H):
        raise Bad("hitting_set is not a list of ints")
    for h in H:
        if not (1 <= h <= N):
            raise Bad("element %d outside [1,%d]" % (h, N))
    Hs = set(H)
    S = [x for x in range(1, N + 1) if x not in Hs]
    seen = {}
    for i, x in enumerate(S):
        cx = x ** 3
        for y in S[i:]:
            s = cx + y ** 3
            if s in seen:
                raise Bad("not cube-Sidon: %r and %r both give %d" % (seen[s], (x, y), s))
            seen[s] = (x, y)
    return len(S), len(Hs), len(H)


# --------------------------------------------------------------- certificates
def check_cert_obj(obj, N_expected=None, T_expected=None, cond_expected=None):
    """Returns stats dict; raises Bad on any defect."""
    if not isinstance(obj, dict):
        raise Bad("not an object")
    N, T, DEN = obj.get("N"), obj.get("T"), obj.get("DEN")
    if not (is_int(N) and N >= 1 and is_int(T) and is_int(DEN) and DEN >= 1):
        raise Bad("bad N/T/DEN")
    cond = obj.get("assume_out_N", False)
    if type(cond) is not bool:
        raise Bad("assume_out_N not boolean")
    if N_expected is not None and N != N_expected:
        raise Bad("N field != file name")
    if T_expected is not None and T != T_expected:
        raise Bad("T field != file name")
    if cond_expected is not None and cond != cond_expected:
        raise Bad("assume_out_N (%r) inconsistent with file name" % cond)
    E = quadruples(N)
    if obj.get("edges") != len(E) or not is_int(obj.get("edges")):
        raise Bad("edges field %r != %d quadruples" % (obj.get("edges"), len(E)))
    tree = obj.get("tree")
    if not isinstance(tree, list) or not tree:
        raise Bad("tree missing/empty")
    inc = [[] for _ in range(N + 1)]
    for k, q in enumerate(E):
        for v in q:
            inc[v].append(k)

    D, K = set(), set()
    if cond:
        K.add(N)
    kcount = [0] * len(E)          # number of members of E[k] lying in K
    nfull = 0                      # number of quadruples entirely inside K
    if cond:
        for k in inc[N]:
            kcount[k] += 1

    def k_add(v):
        nonlocal nfull
        K.add(v)
        for k in inc[v]:
            kcount[k] += 1
            if kcount[k] == 4:
                nfull += 1

    def k_del(v):
        nonlocal nfull
        K.remove(v)
        for k in inc[v]:
            if kcount[k] == 4:
                nfull -= 1
            kcount[k] -= 1

    stack = []                     # [v, phase]; phase 0 = in D-child, 1 = in K-child
    stats = {"nodes": len(tree), "b": 0, "c": 0, "i": 0, "l": 0, "maxdepth": 0}
    done = False
    bound = (T - 1) * DEN
    for pos, node in enumerate(tree):
        if done:
            raise Bad("extra nodes after the tree is complete (pos %d)" % pos)
        if not isinstance(node, list) or not node or not isinstance(node[0], str):
            raise Bad("malformed node at %d" % pos)
        tag = node[0]
        if tag == "b":
            if len(node) != 2 or not is_int(node[1]):
                raise Bad("malformed b node at %d" % pos)
            v = node[1]
            if not (1 <= v <= N) or v in D or v in K:
                raise Bad("illegal branch variable %d at %d" % (v, pos))
            D.add(v)
            stack.append([v, 0])
            stats["b"] += 1
            if len(stack) > stats["maxdepth"]:
                stats["maxdepth"] = len(stack)
            continue
        if tag == "c":
            if len(node) != 1:
                raise Bad("malformed c node at %d" % pos)
            if not (len(D) > T - 1):
                raise Bad("c leaf with |D|=%d <= T-1 at %d" % (len(D), pos))
            stats["c"] += 1
        elif tag == "i":
            if len(node) != 1:
                raise Bad("malformed i node at %d" % pos)
            if nfull <= 0:
                raise Bad("i leaf but no quadruple inside K at %d" % pos)
            # paranoid direct re-check
            if not any(all(x in K for x in E[k]) for v in K for k in inc[v]):
                raise AssertionError("internal bookkeeping error")
            stats["i"] += 1
        elif tag == "l":
            if len(node) != 2 or not isinstance(node[1], dict):
                raise Bad("malformed l node at %d" % pos)
            load = {}
            tot = 0
            seen_idx = set()
            for ks, y in node[1].items():
                if not isinstance(ks, str) or not re.fullmatch(r"0|[1-9][0-9]*", ks):
                    raise Bad("bad index key %r at %d" % (ks, pos))
                k = int(ks)
                if k >= len(E):
                    raise Bad("index %d out of range at %d" % (k, pos))
                if k in seen_idx:
                    raise Bad("repeated index at %d" % pos)
                seen_idx.add(k)
                if not is_int(y) or y <= 0:
                    raise Bad("dual value %r not a positive int at %d" % (y, pos))
                for v in E[k]:
                    if v in D:
                        raise Bad("dual quadruple %d meets D at %d" % (k, pos))
                    load[v] = load.get(v, 0) + y
                tot += y
            for v, w in load.items():
                if w > DEN and v not in K:
                    raise Bad("load %d > DEN on vertex %d not in K at %d" % (w, v, pos))
            if not (len(D) * DEN + tot > bound):
                raise Bad("dual bound too weak at %d: |D|=%d sum=%d" % (pos, len(D), tot))
            stats["l"] += 1
        else:
            raise Bad("unknown node tag %r at %d" % (tag, pos))
        # leaf finished: ascend
        while stack:
            top = stack[-1]
            if top[1] == 0:
                D.remove(top[0])
                k_add(top[0])
                top[1] = 1
                break
            k_del(top[0])
            stack.pop()
        else:
            done = True
    if not done:
        raise Bad("tree truncated: %d open branch(es) at end of list" % len(stack))
    stats.update(N=N, T=T, DEN=DEN, cond=cond, edges=len(E),
                 leaves=stats["c"] + stats["i"] + stats["l"])
    return stats


CERT_RE = re.compile(r"^lower_N(\d+)_T(\d+)(_cond)?\.json$")


def list_certs(min_age=120):
    res = []
    now = time.time()
    for p in sorted(glob.glob(os.path.join(BASE, "certs", "lower_N*_T*.json"))):
        m = CERT_RE.match(os.path.basename(p))
        if not m:
            continue
        age = now - os.path.getmtime(p)
        res.append((p, int(m.group(1)), int(m.group(2)), bool(m.group(3)), age >= min_age))
    return res


def main():
    out_path = os.path.join(HERE, "results.json")
    results = {"witness": {}, "cert": {}}
    if os.path.exists(out_path):
        results = json.load(open(out_path, encoding="utf-8"))
    if "--certs-only" not in sys.argv:
        for N in range(375, 461):
            p = os.path.join(BASE, "data", "tau_%d.json" % N)
            try:
                obj = load_json(p)
                s, hs, hl = check_witness_obj(obj, N)
                r = {"ok": True, "S": s, "H": hs, "dupe": hl != hs, "E": len(quadruples(N)),
                     "claimed": {k: obj.get(k) for k in ("tau", "a", "edges")}}
            except (Bad, OSError, ValueError) as e:
                r = {"ok": False, "err": str(e)}
            results["witness"][str(N)] = r
            print("witness", N, r, flush=True)
    for p, J, T, cond, old in list_certs():
        name = os.path.basename(p)
        st = os.stat(p)
        sig = [st.st_size, st.st_mtime]
        prev = results["cert"].get(name)
        if prev and prev.get("sig") == sig:
            continue
        if not old:
            print("skip (too recent)", name, flush=True)
            continue
        t0 = time.time()
        try:
            stats = check_cert_obj(load_json(p), J, T, cond)
            r = {"ok": True, **stats}
        except (Bad, OSError, ValueError) as e:
            r = {"ok": False, "err": str(e), "N": J, "T": T, "cond": cond}
        r["sig"] = sig
        r["secs"] = round(time.time() - t0, 1)
        results["cert"][name] = r
        print("cert", name, r, flush=True)
    json.dump(results, open(out_path, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
