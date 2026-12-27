# IOK Chemistry Laboratory

A 3D virtual chemistry lab that runs in a web browser. Choose glassware, add elements and compounds in measured amounts, and watch temperature, pH, colours, gases and flames change.

**Open the lab:** https://iok-art.github.io/Labsim/

## What you can do
- Add any of the 118 elements and about 200 compounds to beakers, flasks, test tubes and foam cups.
- Choose a mass or volume, and dilute or concentrated acids and bases.
- Heat on a hotplate, stir, expose to air, or apply a flame.
- Read the digital thermometer, pH meter and volume meter.
- Open **Observation** to see notes, equations and a limiting-reagent summary.
- Run titrations with indicators, electrolysis, and standard cell potentials.
- Undo steps, save experiments in your browser, and copy a lab report.

## Where the reactions come from
The simulator uses built-in rules plus the reviewed file `data/reactions.json`. It does not use AI on this site. If a combination has no entry, it says "no verified data" and offers a **Request this reaction** button that opens a GitHub issue.

## Current status
- Every dataset entry is currently a **draft**. None has been verified against a cited source yet.
- Add `?strict=1` to the web address to show only entries marked `verified`.
- The simulator is designed for phones, tablets and PCs, but has not been tested on every device.
- It needs an internet connection to load the 3D library.
- `data/tests.json` (gas tests, indicators, flame tests) is not shown in the simulator yet.

## Adding or verifying reactions
1. Edit `data/reactions.json`. Copy an existing entry and keep `status` as `draft`.
2. Commit the change. The **Actions** tab checks that the equation balances and the fields are valid.
3. A reviewer checks the entry against a cited source, then sets `status` to `verified` and fills in `source`, `reviewer` and `reviewed_on`.

## Running it on your own computer
Do not open `index.html` directly from your files, because browsers block it from reading `data/`. Run `python -m http.server` in the folder and open `http://localhost:8000`.

## Licence notes
- Choose a licence for the code before sharing it widely.
- Do not copy text from textbooks into the data. Record facts in your own words and cite the source.
- OpenStax Chemistry's section pages currently state CC BY-NC-SA and restrict AI use, so check its terms before using it.
- Database terms differ: PubChem is mostly public domain, NIST data is copyrighted reference data, and the Open Reaction Database is CC-BY-SA-4.0.