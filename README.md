# IOK Chemistry Laboratory

A 3D chemistry lab simulator that runs in any modern browser (phone, tablet, PC). It reads reaction data from `data/reactions.json`, so results come from a reviewed file and not from AI.

## Publish it on GitHub Pages
1. Create a free GitHub account and make a **new public repository** (for example `iok-chemistry-lab`).
2. Upload the files:
   - On a computer: **Add file > Upload files**, drag in `index.html`, `.nojekyll` and the `data` and `tools` folders, then **Commit changes**.
   - The hidden `.github` folder is often skipped by the web uploader. Add the check by choosing **Add file > Create new file**, typing `.github/workflows/validate.yml` as the name, and pasting the contents of that file.
   - Or use Git or GitHub Desktop, which upload everything.
3. Open **Settings > Pages**. Under **Build and deployment**, choose **Deploy from a branch**, pick `main` and `/ (root)`, then **Save**.
4. After about a minute the site is at `https://YOUR-NAME.github.io/REPO-NAME/`.
5. Test it: tap **Add substance**, add hydrochloric acid, then sodium hydroxide. The Observation drop-down should show "Dataset entry, DRAFT".

## Things to know
- **Do not open `index.html` from your files.** Browsers block it from reading `data/`. Use the Pages address, or run `python -m http.server` in the folder and open `http://localhost:8000`.
- **Internet is needed** to load the 3D library. The "Observe (AI)" button hides itself outside Claude.
- **Strict mode:** add `?strict=1` to the address to show only entries marked `verified`. Right now none are verified, so strict mode shows no dataset notes.
- The simulator's built-in reaction rules still run alongside the dataset. The dataset adds checked notes; it does not replace the rules yet.

## Adding and verifying reactions
1. Edit `data/reactions.json` (copy an existing entry). Keep `status` as `draft`.
2. Commit. The **Actions** tab runs `tools/validate.py`. A red cross means an equation does not balance or a field is wrong.
3. A reviewer checks the entry against a cited source, then sets `status` to `verified` and fills `source`, `reviewer` and `reviewed_on`.
4. `data/tests.json` holds gas tests, indicator ranges and flame tests (not shown in the simulator yet).

## Reaction requests
When a student adds a combination that has no dataset entry, a **Request this reaction on GitHub** button appears. It opens a pre-filled issue in this repository (the repository name is read from the web address, so it only appears on `github.io` addresses). Check the **Issues** tab, research each request against a cited source, then add it to `data/reactions.json` as a draft. Issues must be enabled under Settings (they are on by default).

## Licence notes
Choose a licence for the code yourself. Do not copy text from OpenStax or other textbooks into the data: its current section pages say CC BY-NC-SA and restrict AI use. Record facts in your own words and cite the source. See `tools/README` notes in the toolkit for database licences (PubChem, NIST, Open Reaction Database).
