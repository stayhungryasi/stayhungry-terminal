# AI model × effort matrix — runbook

Pipeline for the hub's **AI models** page: reader page id `models` in the BUILT (만든 것) menu, plus the full dashboard at `/p/ai-models/` (Korean) and `/p/ai-models/{en,es,ja}/`. It is NOT a research-library entry (do not create `_source/research/ai-model-effort-matrix/`). Run all commands from this folder. Everything here is public; never add private wording to these files.

A scheduled task runs the check every day. A new edition is published only when Artificial Analysis (AA) shows something new, so most days end at step 1.

Outputs (repo root): `p/ai-models/**`, `live/models.json` (read by the reader page) and `data/models.json` (open data API, same content). Both JSON files are pipeline-owned, so `build.py` never writes them.

## Files
| File | Role |
|---|---|
| `fetch_aa.py` | Reads AA. `--check` = is there anything new; without a flag writes the next three files |
| `registry.json` | Our model id ↔ AA slug, vendor, group, app default level, note. New releases are added automatically |
| `rows.json` | Every measured model × level of this edition (generated, committed) |
| `aa_state.json` | What AA showed at the last edition; `--check` compares against it (generated, committed) |
| `compute_v6.py` | Benchmarks, task weights, scoring, recommendations → `data6.json` (generated, not committed) |
| `build6.py` | Text (findings, notes, sources) + `head6.html` + `body6.html` → Korean page |
| `check6.py` | Pre-publish checks. Exit 1 = do not publish |
| `translate6.py`, `seg6.py`, `tr6.json` | English, Spanish and Japanese pages |
| `make_live.py` | Reader-page/API summary, computed from `data6.json` |
| `hub_build.py` | Regenerates `template.html`, builds the hub and copies it into the repo. `--pin <hash>` pins the changelog entry |
| `view_check.py` | Opens the hub page and the dashboard in 4 languages × 3 sizes (needs `pip install playwright`, Chrome) |
| `data6_prev.json` | Data of the last published edition |

## Steps
1. **Check.** `python3 -B fetch_aa.py --check`. Exit 0 = nothing new: stop here, change nothing. Exit 10 = publish; `why` lists the reasons. Exit 1 = AA could not be read or its layout changed: retry once later in the run, then see "When it breaks".
2. **Fetch.** `python3 -B fetch_aa.py`. Every benchmark value is read from two AA pages and must match exactly, otherwise nothing is written. If `why` had a ruler change, do "Ruler change" first.
3. **New models.** For each model added to `registry.json`: confirm the release on the vendor's own news or docs page, then set `appDefault` (only if the vendor states it) and a short Korean `note`. Leave out what cannot be confirmed.
4. **Compute.** `python3 -B compute_v6.py && python3 -B check6.py --prev data6_prev.json`. Any ERROR = do not publish. Explain index moves of 6 or more in the findings.
5. **Text.** `build6.py` has hand-written sentences: `EXTRA`, `bigShift`, `findings`, `effNotes`, `verdicts`, `support`, `uncert`. Read every one against the new data, rewrite what is no longer true, and mark reversed conclusions with `["x","정정", ...]`. `bigShift` says what changed since the previous edition. The new-release list and the source dates are computed.
6. **Build.** `python3 -B build6.py --page --out ../../../p/ai-models/index.html && python3 -B check6.py ../../../p/ai-models/index.html && python3 -B translate6.py ../../../p/ai-models/index.html && python3 -B make_live.py ../../..`
   `translate6.py` stops and lists sentences without a translation: add them to `tr6.json` as `{en, es, ja}`. Same numbers, same `${...}` and `\n`, no raw double quotes, hub wording (ja 思考量 / 業務 / コスパ, es esfuerzo / área / valor). Sentences where only numbers changed are handled by the script.
7. **Changelog and hub.** Add an entry at the top of `CHANGELOG` in `_source/page.html` (4 languages, `"h":"HEAD"`), then `python3 -B hub_build.py`.
8. **Look.** `python3 -B view_check.py /tmp/shots` must report all views fine; open a few of the screenshots.
9. **Publish.** `cp data6.json data6_prev.json`, commit (not `data6.json`), `git fetch origin main && git rebase origin/main`. If main had moved, run `hub_build.py` again and amend. Push to main. Then `python3 -B hub_build.py --pin <short hash>`, commit, push.
10. **Verify live.** `https://stayhungryasi.com/live/models.json` and `/p/ai-models/` show the new date.
11. **Report** (Korean, to the site owner): new models, changes at the top and in the picks, corrected conclusions, links, what could not be verified.

## Ruler change
AA changes its index now and then. Scores from two versions are never mixed: every row is re-read on the new version, and models AA did not re-measure are dropped and named on the page.
- Read https://artificialanalysis.ai/methodology/intelligence-benchmarking for the benchmark list and weights, and the AA changelog for the reason.
- **Version bump, or one benchmark replaced by another at the same weight:** carry on. Update `FIELDS` in `fetch_aa.py`, `BENCH` and the key in `TASKS` in `compute_v6.py` (same task weight), and the benchmark names in the text. Say on the page that scores cannot be compared with the previous edition. Example: v5.0.2 → v5.1 (2026-12-22), CritPt v2 → FrontierPhysics.
- **Benchmarks added or removed, or weights moved:** the task weights in `TASKS` need a new decision. Do not publish. Propose new weights with the resulting picks, and ask the site owner.

## When it breaks
- Page layout changed: fix the reader (`flight`, `objects`, `ruler`) only when the values can still be confirmed on two pages. Otherwise change nothing and report.
- `check6.py` error, or the two AA pages disagree: do not publish, report which value.
- Nothing half-finished goes to main: an edition is all of rows, text, four languages and hub, or none.

## Guardrails
- Never publish numbers that were not read from AA in this run.
- Task scores are a weighted mapping of AA benchmarks (estimates); the page says so.
- Never touch bot-owned feeds (`crisis.json`, `fear.json`, `spx.json` and others); `hub_build.py` leaves them alone.
- Credit line: stayhungryasi.com
