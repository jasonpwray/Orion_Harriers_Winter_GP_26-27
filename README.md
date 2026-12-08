# Orion Harriers Winter Grand Prix 2026/27

A small static website showing the Winter GP standings: for each of the six tables (Men's and Women's Divisions 1–3) there's a top-5 table you can expand to the full table, and underneath it a chart of each runner's running points total after every race (best 9 scores count).

## What's in here

| File | What it is |
|---|---|
| `index.html` | The page. Loads D3 from a CDN and reads the CSV below. |
| `data/gp_running_totals.csv` | One row per runner per race: points scored, running total (best 9), races run. |
| `build_data.py` | Rebuilds the CSV from the GP spreadsheet. |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. |

## Publish on GitHub Pages

1. Create a new repository on GitHub (e.g. `winter-gp`) and upload these files, keeping the `data` folder.
2. In the repository go to **Settings → Pages**.
3. Under **Build and deployment**, set **Source** to *Deploy from a branch*, pick `main` and `/ (root)`, and save.
4. After a minute the site is live at `https://<your-username>.github.io/winter-gp/`.

## Updating after each race

1. Enter the new results in the spreadsheet as usual (Print sheet).
2. Rebuild the data file:
   ```
   pip install openpyxl
   python build_data.py "Orion_Harriers_Winter_GP_2026-2027_v6.xlsx"
   ```
3. Commit and push the updated `data/gp_running_totals.csv`. The site updates by itself.

The script reads the "Top n Races" value in cell Z39 of the Print sheet (currently 9) and the venue names from the Fixtures sheet, and only includes races that have results.

## Previewing locally

Browsers block reading the CSV when you open `index.html` straight from disk. Run a tiny local server instead:
```
python -m http.server 8000
```
then open http://localhost:8000.
