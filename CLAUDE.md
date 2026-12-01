# CLAUDE.md

Guidance for Claude Code in this repository.

## What this project is

A data story website for Toronto riders: **How much does Toronto weather shape the TTC subway delays riders feel?** It pairs TTC subway delay records (Jan 1, 2025 to Sep 30, 2026) with daily Environment Canada weather from two stations. The analysis uses the 638 days where both overlap.

Each page of the site is a Jupyter notebook rendered to HTML with the code hidden. The audience is a general reader, not a programmer, so every page has to make sense with no code visible. The site is presented as a walkthrough to a client, explained so a school kid could follow.

## How the notebooks are organized

**Each notebook is one chapter with one job.** It answers one part of the story and hands off to the next.

| Notebook | Page | Its one job |
|---|---|---|
| `00_home.ipynb` | index.html | The question, why it matters to riders, the headline answer |
| `01_data.ipynb` | data.html | Where the data comes from, how it was cleaned, and the one daily table everything else uses |
| `02_explore.ipynb` | explore.html | One interactive chart per rider question, each with a plain-language takeaway |
| `03_model.ipynb` | predict.html | Two regressions (daily delay minutes, daily delay count) in plain words, a conclusion and one limitation |

**Every section follows the same rhythm:**

1. A Markdown heading that names what the reader learns (not what the code does)
2. Code cells (hidden on the site)
3. The output: a chart or a small summary
4. A Markdown takeaway in plain language, with a number in it ("About two of every three logged incidents didn't delay anyone.")

Each notebook ends with a "Continue to …" link to the next page.

**`01_data.ipynb` section order:**

1. Intro, Sources, Why two weather stations
2. Setup (imports, `project_root`)
3. Weather: `load_station()`, Toronto City, Pearson, cleaning decisions
4. TTC delays: load, 0-minute decision, `when` and `date` columns, filter, group to one row per day
5. Merge and save: stations → `daily_weather`, then + `daily_delays` → the daily table, saved to `data/processed/`

## Data flow

```
data/raw/  (TTC CSV, cached weather JSON)
   └─ 01_data.ipynb ─┬→ data/processed/ttc_weather_daily.csv   (one row per day, 638 rows)
                     │     ├─ 02_explore.ipynb
                     │     └─ 03_model.ipynb
                     └→ data/processed/ttc_delays_waited.csv   (one row per delay, 16,554 rows)
                           └─ 02_explore.ipynb
```

- **Grain matters.** The TTC CSV has one row per incident. Weather and the daily table have one row per day. Say which grain a table is at whenever it changes.
- **The merge key is `date`:** lowercase, `datetime64`, one row per day, on every table. `when` (full timestamp) stays on the incident table for hour-of-day charts.
- **Re-reading a CSV turns dates back into text.** Use `pd.read_csv(path, parse_dates=["date"])`.
- Notebooks 02 and 03 read the processed CSV. They never re-clean raw data.
- The weather API is called once, and the JSON is cached in `data/raw/`. Don't delete it or re-fetch.

**Cleaning decisions (already made, keep them):** 0-minute incidents are excluded from the daily count because riders didn't wait. Trace precipitation (flag `T`) counts as 0. A blank gust means a calm day (gusts are only recorded above about 30 km/h). Snow on ground from May to Oct counts as 0. Line codes become rider names (Line 1 Yonge-University, Line 2 Bloor-Danforth, Line 4 Sheppard); the 6 delays with a blank or bus/streetcar route in Line are labelled "Unknown", not dropped, so totals match the daily table.

## How we work

Three roles:

- **Bo** owns the story and the decisions. He predicts the key number before a cell runs, checks the sanity numbers, writes the plain-language takeaways, and runs every Git command.
- **Claude (chat)** helps brainstorm, plan the next step and review results.
- **Claude Code** implements one step at a time in this repo.

**The loop, for each step:**

1. **Plan.** State which section and which cells will change, and the number we expect (row count, total) before running.
2. **Implement one step.** One section or one pattern per change, never a whole notebook at once.
3. **Explain.** Give each new code cell a one-line comment saying what it does in plain English.
4. **Check.** Restart the kernel and Run All. Report the sanity numbers (shape, nulls, date range) against the prediction.
5. **Hand back.** Bo reads the diff, writes or edits the takeaway, and commits.

## Rules for Claude Code

- Work one step at a time, and stop after each step for Bo to review.
- Don't write the final Markdown takeaways. Leave a placeholder, `> TAKEAWAY (Bo):` followed by the numbers it should mention. The story is in Bo's voice.
- Don't run `git commit`, `git push` or branch commands. Bo runs Git.
- Install packages with `uv add <package>` in the terminal, never `pip` or `!pip` in a notebook.
- No scratch or check cells in committed notebooks. Experiments go in `notebooks/scratch.ipynb`, which is git-ignored.
- Evidence cells whose output appears on the site are fine, but their output must be in rider language (no codes or column names).
- Check cells keep their output in the notebook but are tagged `hide-output` so the site build drops that output.
- Keep the cleaning decisions above. If the data suggests one is wrong, say so and ask. Don't change it silently.
- A table's variable name says what it is (`toronto_city`, `pearson`, `daily_delays`, `daily_weather`), with no `_v2` or `_from_function` suffixes.
- Before saying a step is done, Restart and Run All from the top.

## Conventions

- **Environment:** uv (`uv sync`, `uv add`). Python 3.12+, pandas 3 (text columns show as `str`).
- **Git:** a branch per feature (`analysis/...` for notebooks, `site/...` for the site build), with a pull request on GitHub for each. Commit prefixes: feat, fix, refactor, style, chore, docs, data. nbstripout strips outputs on commit.
- **Charts:** Plotly for the site (interactive), matplotlib or seaborn for quick checks. Every chart has a title that states the finding, labelled axes with units, and a takeaway under it.
- **Site build:** `uv run python site/build.py --all` runs each notebook fresh and exports it with nbconvert's Python API (code hidden, like `--no-input`) through the custom `ttc` Jinja template. `PAGES` in `site/build.py` is the one list of pages; the nav and the Continue links are made from it and passed to the template as `resources["site"]`. Tailwind, Google Fonts (Archivo) and Font Awesome come from a CDN only, because each HTML page must be self-contained.
