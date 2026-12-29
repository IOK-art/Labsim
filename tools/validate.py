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

HAZ_TYPES = {"none", "flammable_gas", "flammable_liquid", "explosive_mixture", "toxic_gas", "toxic", "carcinogen", "corrosive",
             "irritant", "oxidiser", "violent_reaction", "eye_damage", "heat"}
LEGACY = ("flame_colour", "gas_colour", "solution_colour", "precipitate_colour")

def check_obs(o):
    e = []
    for k in LEGACY:
        if k in o: e.append(f"'{k}' is the old format; use the structured '{k.split('_')[0]}' object with description and render_hex")
    for k in ("flame", "solution", "precipitate", "solid_product", "gas"):
        x = o.get(k)
        if x is None: continue
        if not x.get("description"): e.append(f"{k}: needs a description (what is observed)")
        h = x.get("render_hex")
        if h not in (None, "") and not HEX.match(h): e.append(f"{k}.render_hex must be #rrggbb or null")
    g = o.get("gas")
    if g:
        if g.get("visibility") not in ("visible", "not_visible"): e.append("gas.visibility must be 'visible' or 'not_visible'")
        elif g["visibility"] == "not_visible" and g.get("render_hex"): e.append("a gas that is not visible must have render_hex null (do not draw colourless gas as white)")
        elif g["visibility"] == "visible" and not g.get("render_hex"): e.append("a visible gas needs a render_hex")
    t = o.get("thermal")
    if t:
        if t.get("direction") not in ("increase", "decrease", "none"): e.append("thermal.direction must be increase, decrease or none")
        if t.get("size") not in ("small", "moderate", "large", "none"): e.append("thermal.size must be small, moderate, large or none")
        if t.get("delta_c") is not None and not isinstance(t["delta_c"], (int, float)): e.append("thermal.delta_c must be a number or null")
    return e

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
    e += check_obs(r.get("observations", {}))
    hz = r.get("hazards")
    if not isinstance(hz, list) or not hz: e.append("hazards must be a list (use [{'type': 'none'}] if there is none)")
    else:
        for h in hz:
            if h.get("type") not in HAZ_TYPES: e.append(f"hazard type '{h.get('type')}' is not one of {sorted(HAZ_TYPES)}")
    if "hazard" in r: e.append("'hazard' is the old format; use the 'hazards' list")
    if not r.get("simulation_restrictions"): e.append("simulation_restrictions needed (what the simulator must not show)")
    if "dH_kJ_per_mol" in r and thermo:
        try:
            tot = lambda items: sum(it.get("n", 1) * thermo[it["f"] + "(" + it["state"] + ")"] for it in items)
            calc = tot(r["products"]) - tot(r["reactants"]); stated = r["dH_kJ_per_mol"]
            if abs(calc - stated) > max(5, abs(calc) * .05):
                e.append(f"stated dH {stated} disagrees with tabulated formation enthalpies ({calc:.1f})")
        except KeyError: pass
    if r["status"] == "verified":
        src = r.get("sources")
        if not src or not all(x.get("title") and x.get("locator") for x in src): e.append("verified entries need 'sources': a list of {title, locator} (for example a book and page)")
        rv = r.get("review")
        if not rv or not (rv.get("reviewer") and rv.get("date") and rv.get("decision") == "approved"): e.append("verified entries need a 'review' record: {reviewer, date, decision: 'approved'}")
    elif r["status"] == "draft":
        if not r.get("verify_against"): e.append("draft entries need 'verify_against' (where the reviewer should check them)")
    else: e.append("status must be 'draft' or 'verified'")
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
