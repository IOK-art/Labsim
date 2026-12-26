#!/usr/bin/env python3
"""Checks every reaction in data/reactions.json.  Run:  python tools/validate.py
Exit code 1 if any entry fails, so it can run on every GitHub pull request."""
import json, re, sys, pathlib
EL = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split()
STATES = {"s", "l", "g", "aq"}
HAZ = {"none", "caution", "danger", "toxic"}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")

def parse(f):
    """'Ca(OH)2' -> atoms; 'SO4^2-' -> atoms + charge. Returns (dict, charge)."""
    charge = 0
    m = re.match(r"^(.*?)(?:\^(\d*)([+-]))?$", f)
    f, d, sign = m.group(1), m.group(2), m.group(3)
    if sign: charge = (int(d) if d else 1) * (1 if sign == "+" else -1)
    stack = [{}]; i = 0
    while i < len(f):
        c = f[i]
        if c == "(":
            stack.append({}); i += 1
        elif c == ")":
            i += 1; n = re.match(r"\d+", f[i:]); k = int(n.group()) if n else 1; i += len(n.group()) if n else 0
            top = stack.pop()
            for a, v in top.items(): stack[-1][a] = stack[-1].get(a, 0) + v * k
        else:
            m2 = re.match(r"([A-Z][a-z]?)(\d*)", f[i:])
            if not m2 or m2.group(1) not in EL: raise ValueError(f"bad formula '{f}'")
            k = int(m2.group(2)) if m2.group(2) else 1
            stack[-1][m2.group(1)] = stack[-1].get(m2.group(1), 0) + k; i += len(m2.group())
    if len(stack) != 1: raise ValueError(f"unbalanced brackets in '{f}'")
    return stack[0], charge

def side(items):
    atoms, charge = {}, 0
    for it in items:
        a, c = parse(it["f"]); n = it.get("n", 1)
        for k, v in a.items(): atoms[k] = atoms.get(k, 0) + v * n
        charge += c * n
    return atoms, charge

def check(r, thermo):
    e = []
    for k in ("id", "type", "reactants", "products", "status"):
        if k not in r: e.append(f"missing '{k}'")
    if e: return e
    try:
        la, lc = side(r["reactants"]); ra, rc = side(r["products"])
        if la != ra: e.append(f"atoms do not balance: {la} vs {ra}")
        if lc != rc: e.append(f"charge does not balance: {lc} vs {rc}")
    except ValueError as x: e.append(str(x))
    for it in r["reactants"] + r["products"]:
        if it.get("state") not in STATES: e.append(f"{it['f']}: state must be one of {sorted(STATES)}")
    o = r.get("observations", {})
    for k in ("flame_colour", "solution_colour", "precipitate_colour", "gas_colour"):
        if o.get(k) not in (None, "") and not HEX.match(o[k]): e.append(f"{k} must be #rrggbb")
    if r.get("hazard", "none") not in HAZ: e.append(f"hazard must be one of {sorted(HAZ)}")
    # heat check against tabulated formation enthalpies (data/thermo.json), if all species are listed
    if "dH_kJ_per_mol" in r and thermo:
        try:
            tot = lambda items: sum(it.get("n", 1) * thermo[it["f"] + "(" + it["state"] + ")"] for it in items)
            calc = tot(r["products"]) - tot(r["reactants"]); stated = r["dH_kJ_per_mol"]
            if abs(calc - stated) > max(5, abs(calc) * .05):
                e.append(f"stated dH {stated} disagrees with tabulated formation enthalpies ({calc:.1f})")
        except KeyError: pass
    if r["status"] == "verified":
        for k in ("source", "reviewer", "reviewed_on"):
            if not r.get(k): e.append(f"verified entries need '{k}'")
    elif r["status"] != "draft": e.append("status must be 'draft' or 'verified'")
    if r["status"] == "draft" and not r.get("verify_against"): e.append("draft entries need 'verify_against' (where the reviewer should check them)")
    return e

if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    data = json.loads((root / "data/reactions.json").read_text(encoding="utf-8"))
    tp = root / "data/thermo.json"; thermo = json.loads(tp.read_text()) if tp.exists() else {}
    thermo = {k: v for k, v in thermo.items() if not k.startswith("_")}
    bad = 0; seen = set()
    for r in data["reactions"]:
        errs = check(r, thermo)
        if r.get("id") in seen: errs.append("duplicate id")
        seen.add(r.get("id"))
        print(("OK   " if not errs else "FAIL ") + str(r.get("id")) + f" [{r.get('status')}]")
        for x in errs: print("       -", x)
        bad += bool(errs)
    v = sum(r.get("status") == "verified" for r in data["reactions"])
    print(f"\n{len(data['reactions'])} entries, {v} verified, {bad} failing")
    sys.exit(1 if bad else 0)
