#!/usr/bin/env python3
"""Fetch compound facts from PubChem into data/compounds.json.  Run on YOUR computer (needs internet):
    python tools/fetch_pubchem.py data/compounds_wanted.txt
Reads one compound name per line.  Be polite: this waits between requests (PubChem servers are shared)."""
import json, re, sys, time, datetime, urllib.parse, urllib.request
BASE = "https://pubchem.ncbi.nlm.nih.gov/rest"
def get(url):
    with urllib.request.urlopen(url, timeout=30) as r: return json.load(r)
def strings(node, out=None):
    """Collect every 'String' value anywhere inside a PUG-View JSON tree."""
    out = [] if out is None else out
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "String" and isinstance(v, str): out.append(v)
            else: strings(v, out)
    elif isinstance(node, list):
        for v in node: strings(v, out)
    return out
def hcodes(texts): return sorted({c for t in texts for c in re.findall(r"\bH\d{3}[A-Za-z]?\b", t)})
def one(name):
    q = urllib.parse.quote(name)
    p = get(f"{BASE}/pug/compound/name/{q}/property/MolecularFormula,MolecularWeight,IUPACName/JSON")["PropertyTable"]["Properties"][0]
    cid = p["CID"]; time.sleep(.35)
    def view(h):
        try: return strings(get(f"{BASE}/pug_view/data/compound/{cid}/JSON?heading={urllib.parse.quote(h)}"))
        except Exception: return []
    col = view("Color/Form"); time.sleep(.35); ghs = view("GHS Classification"); time.sleep(.35)
    return {"name": name, "cid": cid, "formula": p["MolecularFormula"], "molar_mass": p["MolecularWeight"], "iupac": p.get("IUPACName"),
            "colour_form_text": col[:3], "ghs_hazard_codes": hcodes(ghs),
            "source": "PubChem (public domain; individual depositor data can carry its own licence, so check before reuse)",
            "retrieved": datetime.date.today().isoformat(), "status": "draft"}
if __name__ == "__main__":
    names = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip() and not l.startswith("#")]
    out = []
    for n in names:
        try: out.append(one(n)); print("ok  ", n)
        except Exception as e: print("FAIL", n, e)
        time.sleep(.35)
    json.dump({"compounds": out}, open("data/compounds.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
