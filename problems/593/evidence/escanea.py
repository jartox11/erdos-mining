"""Busca huecos y trucos en el cierre de imports de FCAdapter y guarda SHA-256 de cada archivo."""
import json, re, hashlib, os
A = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(A, "..", "ws")
mods = sorted(json.load(open(os.path.join(A, "..", "compila.json")))["modulos"])
P = re.compile(r"\b(sorry|admit|axiom|native_decide|bv_decide|unsafe|extern|implemented_by|csimp|run_cmd|run_tac|run_elab|run_meta|initialize|builtin_initialize|macro|macro_rules|elab|elab_rules|syntax|notation|infix\w*|opaque|partial|ofReduceBool|trustCompiler|addDecl|addDeclWithoutChecking|skipKernelTC|set_option|local instance|attribute)\b|#eval")
tot = lin = 0; ext = set()
with open(os.path.join(A, "sources.sha256"), "w", newline="\n") as h:
    for m in mods:
        r = m.replace(".", "/") + ".lean"; b = open(os.path.join(W, r), "rb").read().replace(b"\r\n", b"\n")
        h.write(hashlib.sha256(b).hexdigest() + "  " + r + "\n"); t = b.decode(); lin += t.count("\n")
        ext |= set(re.findall(r"^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?(\S+)", t, re.M)) - set(mods)
        s = re.sub(r"/-.*?-/", lambda x: "\n" * x.group(0).count("\n"), t, flags=re.S)
        for i, l in enumerate(s.split("\n"), 1):
            l = re.sub(r"--.*", "", l)
            if P.search(l): tot += 1; print(f"{r}:{i}: {l.strip()[:150]}")
print(f"{len(mods)} módulos, {lin} líneas, {tot} coincidencias; imports ajenos a Mathlib: {sorted(e for e in ext if not e.startswith('Mathlib'))}")
