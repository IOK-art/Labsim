#!/usr/bin/env python3
"""Mark a reaction as verified, but only if a source and a review record are supplied and the entry passes every check.

    python tools/mark_verified.py ID --title "Chemistry textbook, 3rd ed." --locator "p. 214, Table 8.2" --reviewer "A. Teacher" [--licence "CC BY"]
Run it from the repository folder. It edits data/reactions.json."""
import json, sys, argparse, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validate as v
root = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("id"); ap.add_argument("--title", required=True); ap.add_argument("--locator", required=True)
ap.add_argument("--reviewer", required=True); ap.add_argument("--licence", default="")
a = ap.parse_args()
path = root / "data/reactions.json"; data = json.loads(path.read_text(encoding="utf-8"))
r = next((x for x in data["reactions"] if x["id"] == a.id), None)
if not r: sys.exit(f"no reaction with id '{a.id}'")
cand = dict(r, status="verified", sources=(r.get("sources") or []) + [{"title": a.title, "locator": a.locator, "licence": a.licence}],
            review={"reviewer": a.reviewer, "date": datetime.date.today().isoformat(), "decision": "approved"})
errs = v.check(cand, {})
if errs: sys.exit("not marked verified:\n  - " + "\n  - ".join(errs))
r.update(cand); r.pop("verify_against", None)
path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"); print("marked verified:", a.id)
