# Repository workflow

## Layout

- `xframe/model/`: xFrame data model (JSON), one file per concept: models with their weights, runtimes, results and contributions (`model-model.json`); organizations and families; architectures; languages, licences, benchmarks, hardware and runtimes (`reference-model.json`); sources; and micro-root's alternatives to Canary (`alternative-model.json`).
- `xframe/data/`: the content, keyed by entity name. Models live in `xframe/data/models/<group>.json`: `speech-recognition.json`, `voice-pipeline.json`, `speech-output.json` and `language.json`, filed by the first entry of the model's `kinds`. These files are the source of truth: edit them, never the generated output or pages.
- `xframe/output/`: a link to `docs/data/`, so the consolidator writes its files (`consolidated.schema.json`, `consolidated_data.json`, their `.js` forms and `consolidation_log.txt`) straight under `docs/`, where the site reads them. They are never committed: `.gitignore` leaves them out, and the workflow generates them on its runner before it publishes.
- `models/`, `benchmarks/published-results.md`, `benchmarks/micro-root-measurements.md`, `systems/canary-alternatives.md` and `references/sources.md`: generated from the data by `tools/build_pages.py`. Commit them with every data change: pull requests check that they are current.
- `architectures/`, `benchmarks/README.md` and `methodology.md`, `inference/`, `speech/`, `multimodal/`, `systems/` (apart from `canary-alternatives.md`) and `references/README.md`: written by hand. They cite sources as `[source-id](../references/sources.md#source-id)`; the check fails on an id that is not in `xframe/data/sources.json`.
- `docs/`: the public web site and nothing else: `continuous.html` (the Continuous UI, adapted from Cooking's), `index.html`, `.nojekyll`, and `data/`, the consolidated data, which only the consolidator writes. The workflow publishes `docs/` to GitHub Pages. In a checkout, run the consolidator before opening `continuous.html`.
- `tools/check_data.py`: checks what the consolidator does not: every foreign key resolves, every model cites sources, a `micro_root` figure cites a micro-root source and only then, a verified source has an address and the day it was read, and exactly one alternative is the baseline.

## Consolidating

Use the current xFrame consolidator from the xFrame.ai repository (`actions/consolidate/consolidate.min.js`, Node.js 22 or newer):

```bash
node /path/to/xFrame.ai/actions/consolidate/consolidate.min.js \
  --working-dir xframe --js \
  --note "Describe the data or model changes" \
  --author "${USER:-unknown}"
python3 tools/check_data.py
python3 tools/build_pages.py   # profiles, result pages and sources
```

Check `docs/data/consolidation_log.txt` for a successful exit and zero validation errors. Commit the data and the generated pages, not `docs/data/`.

Model constraints the consolidator enforces, which shaped this model:
- An entity has at most 7 non-array fields, so related fields are grouped in composites (`model.about`, `model.build`, `model_result.metric`, `alternative.fit`). `model` has all seven.
- Field names have at most 2 underscores.
- Keep foreign keys as top-level fields: one inside a non-key composite is checked against the whole composite.

## Content rules

- Every fact comes from a source listed in the record's `sources` (or the result's `source_id`), read when the data was written: an original paper, the official model card, repository or documentation, a technical benchmark report, or a reproducible community evaluation. A source cited only second-hand goes in with `verified: false`.
- Every result says what kind of claim it is in `evidence`: `published` (the makers or a leaderboard), `independent` (a third party), `micro_root` (micro-root's own boards and fixtures, citing a `micro_root` source), or `estimate` (worked out here; say how in `note`). Put the conditions in `metric.setup`: precision, runtime, hardware, clip, normalization. Never write a figure no source gives.
- Weights: `official` only when the model's makers publish the file; `community` for anyone else's conversion; `micro_root` for micro-root's own. Give the size in MB (10^6 bytes) when the page shows it.
- Runtime support: `official` only when the runtime's or the model's makers document it.
- `limitations` are facts with sources; `recommendations` are this collection's own advice for local deployment, and the profile says so.
- Do not treat a ranking as universal. Leaderboard averages change when the leaderboard changes its test sets (the Open ASR Leaderboard did in May 2026), and hardware, quantization, language, audio and implementation all move results.
- `about.verified` is the day the record was last checked against its sources. Update it when you check a record again, even if nothing changed.
- micro-root is a private repository: cite its documents as `micro_root` sources, whose notes say so, and link the hand-written pages to `systems/micro-root.md` rather than to GitHub.

## Contributing a model

Anyone may add or correct a model through a pull request. When you help someone do so:

1. **One model per pull request.** Add the organization, family, licence, architecture, languages, runtimes, benchmarks, hardware and sources it needs in the same pull request, and nothing else.
2. **Check it is new.** Search `xframe/data/models/` for the model, its checkpoint name and close variants. A different size of checkpoint is its own model in the same family.
3. **Pick the file** by the model's main kind (first entry of `kinds`). `model_id` is the checkpoint name in lower case with hyphens.
4. **Fill in the model** following `xframe/model/model-model.json` and the content rules: `about` (summary, provenance, release day, card, paper, verified day), `build` (parameters and input limits), kinds, modalities, capabilities, languages, limitations, recommendations, weights, runtimes, results and sources.
5. **Record the contribution** in `contributions`: `{"contribution_key": {"position": 1}, "date": "YYYY-MM-DD", "change": "added"}`, with the day the pull request is opened in UTC. Contributors are anonymous by default: set `contributor` only when they ask, exactly as they ask, never from their GitHub account or commits, and never an email address. A correction appends the next `position` with `change` `corrected` or `extended` and a short `note`.
6. **Consolidate, check and build the pages** as above, fix every error, and commit the data and pages (not `docs/data/`).
7. **Open the pull request** titled "Add model: <name>" or "Correct model: <name>", listing the sources read.

## Micro-root's alternatives

`xframe/data/alternatives.json` holds one record per model considered as micro-root's recognizer. `fit.latency_ms` is the time for a 2.0 s spoken command on the Orange Pi 5B; `fit.evidence` says whether it was measured on micro-root, published for another board, or estimated (with the method in `note`). When micro-root measures a model, add the figures to the model's `results` as `micro_root` and update the alternative's `fit`. `systems/micro-root.md` describes today's pipeline and the measurements that would replace the estimates.

## Continuous integration and Pages

`.github/workflows/consolidate-and-publish.yml` runs on pull requests, on `main` when `xframe/`, `docs/`, `tools/` or the workflow changes, and on manual dispatch:

1. It checks that the generated pages are current (`tools/build_pages.py --check`), runs the xFrame consolidate action (`exergy-connect/xFrame.ai/actions/consolidate@main`, with `js: true`), which writes `docs/data/` through the `xframe/output` link, and runs `tools/check_data.py`. Any failure stops the run.
2. On a pull request that is all: it is the check a contribution has to pass, and nothing is published.
3. On `main`, and in a manual run on `main`, it publishes the runner's `docs/` to GitHub Pages with the official Pages actions, through the `github-pages` environment. Protection rules on that environment (Settings > Environments, such as required reviewers) can hold a deployment until someone approves it. A change to Markdown pages alone does not publish.

Pages must use "GitHub Actions" as its source (Settings > Pages); otherwise the publish step is skipped with a warning. The workflow commits nothing. Because `docs/data/` is generated fresh on each run, the consolidated data's change record holds only that run. Do not edit `docs/data/` or the generated pages by hand.

## Agents on the site (WebMCP)

`docs/continuous.html` offers every control people have as [WebMCP](https://webmachinelearning.github.io/webmcp/) tools, registered with `document.modelContext.registerTool()` once the data has loaded (and `navigator.modelContext` in older browsers). Each tool returns JSON text; an error comes back as `{"error": "..."}`. Page-changing tools return the page state afterwards, and the address updates as it does for people.

| Tool | Does | Changes the page |
| --- | --- | --- |
| `get_page_state` | The view, sort, map axes, search, fits, language and liked filters, the open model, the family the link limits the page to, the models shown, and every value each control accepts | No |
| `find_models` | Look up models by `text`, `kind`, `language`, `fits`, `max_parameters_m`, `streaming`, `license_commercial` and `liked_only`, sorted and limited | No |
| `get_model` | One model's whole profile: identity, architecture, parameters, modalities and languages, limits, licence, weights, runtimes, results with their evidence, limitations, recommendations, sources | No |
| `compare_with_canary` | What replacing Canary-1B v2 with a model would change in micro-root, beside Canary's own figures | No |
| `set_view` | Timeline, orbit (with `centre`), grid or spectrum (with `sort`), map (with `down` and `across`), or canary (the adjacent possible) | Yes |
| `search` | Type into the search box; empty text clears it | Yes |
| `set_fits_filter` | Pick in the Fits menu (Orange Pi 5B, laptop, GPU), or none | Yes |
| `set_language_filter` | Pick in the Language menu, or none | Yes |
| `set_liked_filter` | Show only liked models, or all | Yes |
| `like_model` | Like or unlike a model, as the green heart does | Yes, in this browser's local storage |
| `open_model` | Open a model full screen | Yes |
| `close_model` | Zoom back out | Yes |
| `focus_model` | Highlight a model and its links in the current view | Yes |
| `get_share_link` | The link Share or Copy link gives for a model | No |
| `set_zoom` | Zoom from 1 (everything) to 4 (closest) | Yes |

The read-only tools carry `readOnlyHint`; `find_models`, `get_model` and `compare_with_canary` also carry `untrustedContentHint`, because contributors write model text. No tool sends anything off the page.

When you add a control to the page, add its tool in the "Agents" block of `docs/continuous.html` and a row here.

## Git

- Work on a feature branch and push it; do not hand over patches.
- Do not add AI credit or attribution lines (such as `Co-Authored-By`) to commits or pull requests.
