"""Negative controls for indep_check.py (mutations are made in memory only)."""
import copy, os, sys
from indep_check import BASE, Bad, load_json, check_witness_obj, check_cert_obj


def expect_bad(label, fn):
    try:
        fn()
    except Bad as e:
        print("REJECTED  %-44s -> %s" % (label, e))
        return str(e)
    print("ACCEPTED  %-44s  (control did not trigger)" % label)
    return None


def main():
    # (a) witness with one hitting-set element removed
    for N in (375, 420, 460):
        w = load_json(os.path.join(BASE, "data", "tau_%d.json" % N))
        check_witness_obj(w, N)
        rej = 0
        for h in w["hitting_set"]:
            m = dict(w, hitting_set=[x for x in w["hitting_set"] if x != h])
            try:
                check_witness_obj(m, N)
            except Bad as e:
                if rej == 0:
                    print("REJECTED  witness N=%d minus element %d -> %s" % (N, h, e))
                rej += 1
        print("  (a) N=%d: %d of %d single-element removals rejected" % (N, rej, len(w["hitting_set"])))
        m = dict(w, hitting_set=w["hitting_set"] + [N + 1])
        expect_bad("witness N=%d with out-of-range element" % N, lambda: check_witness_obj(m, N))
    # (b), (c) certificates
    for name in sys.argv[1:] or ["lower_N300_T56.json", "lower_N425_T84.json"]:
        c = load_json(os.path.join(BASE, "certs", name))
        st = check_cert_obj(c)
        print("original %s valid (%d nodes)" % (name, st["nodes"]))
        DEN = c["DEN"]
        # (b) bump one dual value by 1 where a load is exactly tight, else by DEN
        done = False
        for pos, node in enumerate(c["tree"]):
            if node[0] != "l" or not node[1]:
                continue
            k = next(iter(node[1]))
            for bump in (DEN,):
                m = dict(c, tree=list(c["tree"]))
                m["tree"][pos] = ["l", dict(node[1], **{k: node[1][k] + bump})]
                r = expect_bad("%s leaf@%d y[%s]+=%d" % (name, pos, k, bump), lambda: check_cert_obj(m))
                if r and r.startswith("load"):
                    done = True
            if done:
                break
        # (c) last node deleted
        m = dict(c, tree=c["tree"][:-1])
        expect_bad("%s last node deleted" % name, lambda: check_cert_obj(m))
        # extras
        m = dict(c, tree=c["tree"] + [c["tree"][-1]])
        expect_bad("%s last node duplicated" % name, lambda: check_cert_obj(m))
        m = dict(c, T=c["T"] + 1)
        expect_bad("%s with T+1" % name, lambda: check_cert_obj(m))
        m = dict(c, edges=c["edges"] + 1)
        expect_bad("%s with edges+1" % name, lambda: check_cert_obj(m))


main()
