# Repository workflow

## Layout

- `xframe/model/`: the xFrame data model (JSON), one file per concept: models with their weights, runtimes, results and contributions (`model-model.json`); organizations and families; architectures; languages, licences, benchmarks, hardware and runtimes (`reference-model.json`); sources; the study itself, as topics with findings, metrics, quantization schemes, pipeline stages and systems (`knowledge-model.json`); and micro-root's alternatives to Canary (`alternative-model.json`).
- `xframe/data/`: the content, keyed by entity name, in one folder per area: `models/`, `architectures/`, `benchmarks/`, `inference/`, `speech/`, `multimodal/`, `systems/` and `references/`. Each area's `topics.json` holds its topics and their findings. Models live in `models/<group>.json` (`speech-recognition`, `voice-pipeline`, `speech-output`, `language`), filed by the first entry of the model's `kinds`. These files are the source of truth, and the only place content goes: the repository has no content in Markdown.
- `xframe/output/`: a link to `docs/data/`, so the consolidator writes its files (`consolidated.schema.json`, `consolidated_data.json`, their `.js` forms and `consolidation_log.txt`) straight under `docs/`, where the site reads them. They are never committed: `.gitignore` leaves them out, and the workflow generates them on its runner before it publishes.
- `docs/`: the public web site and nothing else: `continuous.html` (the Continuous UI, adapted from Cooking's), `index.html`, `.nojekyll`, and `data/`, the consolidated data, which only the consolidator writes. In a checkout, run the consolidator before opening `continuous.html`.
- `tools/check_data.py`: checks what the consolidator does not. It reads the references from the model files, so every foreign key and every array of entity ids resolves wherever it appears. It also checks that every model cites sources, that a finding with evidence verified, makers_claim, independent or micro_root cites a source, that a `micro_root` figure cites a micro-root source, that a verified source has an address and the day it was read, and that exactly one alternative is the baseline.

## Consolidating

Use the current xFrame consolidator from the xFrame.ai repository (`actions/consolidate/consolidate.min.js`, Node.js 22 or newer):

```bash
node /path/to/xFrame.ai/actions/consolidate/consolidate.min.js \
  --working-dir xframe --js \
  --note "Describe the data or model changes" \
  --author "${USER:-unknown}"
python3 tools/check_data.py
```

Check `docs/data/consolidation_log.txt` for a successful exit and zero validation errors. Commit the data, not `docs/data/`.

Model constraints the consolidator enforces, which shaped this model:
- An entity has at most 7 non-array fields, so related fields are grouped in composites (`model.about`, `model.build`, `model_result.metric`, `alternative.fit`, `system.budget`, `system_component.footprint`). `model` has all seven.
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
- Findings: one statement of one to three plain sentences that stands on its own (name the model, never "it"), with its figures and their conditions. `evidence` is `verified` (read in the source), `makers_claim`, `independent`, `micro_root`, `estimate` (say how in `note`), `recommendation` (this collection's advice) or `open_question` (could not be settled). Tag every record the statement is about: models, architectures, runtimes, metrics, quantizations, stages, hardware, benchmarks.
- micro-root is a private repository: cite its documents as `micro_root` sources, whose notes say so.

## Contributing

Anyone may add or correct a model or a topic through a pull request. When you help someone do so:

1. **One model or one topic per pull request.** Add the organization, family, licence, architecture, languages, runtimes, benchmarks, hardware and sources it needs in the same pull request, and nothing else.
2. **Check it is new.** Search `xframe/data/` for the model, its checkpoint name and close variants, or for the subject of the topic. A different size of checkpoint is its own model in the same family. Add findings to an existing topic rather than a second topic on the same subject.
3. **Pick the file.** A model goes in `models/` by its main kind (first entry of `kinds`), with `model_id` the checkpoint name in lower case with hyphens. A topic goes in its area's `topics.json`, with `topic_id` starting with the area, and `parent_topic_id` the area's overview topic.
4. **Fill in the record** following `xframe/model/` and the content rules: for a model, `about` (summary, provenance, release day, card, paper, verified day), `build` (parameters and input limits), kinds, modalities, capabilities, languages, limitations, recommendations, weights, runtimes, results and sources; for a topic, its summary, findings in order and sources.
5. **Record the contribution** of a model in `contributions`: `{"contribution_key": {"position": 1}, "date": "YYYY-MM-DD", "change": "added"}`, with the day the pull request is opened in UTC. Contributors are anonymous by default: set `contributor` only when they ask, exactly as they ask, never from their GitHub account or commits, and never an email address. A correction appends the next `position` with `change` `corrected` or `extended` and a short `note`. For a topic, update `verified`.
6. **Consolidate and check** as above, fix every error, and commit the data (not `docs/data/`).
7. **Open the pull request** titled "Add model: <name>", "Correct model: <name>" or "Topic: <title>", listing the sources read.

## Micro-root's alternatives

`xframe/data/systems/alternatives.json` holds one record per model considered as micro-root's recognizer. `fit.latency_ms` is the time for a 2.0 s spoken command on the Orange Pi 5B; `fit.evidence` says whether it was measured on micro-root, published for another board, or estimated (with the method in `note`). When micro-root measures a model, add the figures to the model's `results` as `micro_root` and update the alternative's `fit`. The topic `systems-micro-root` and the system `micro-root-connector` describe today's pipeline and the measurements that would replace the estimates.

## Continuous integration and Pages

`.github/workflows/consolidate-and-publish.yml` runs on pull requests, on `main` when `xframe/`, `docs/`, `tools/` or the workflow changes, and on manual dispatch:

1. It runs the xFrame consolidate action (`exergy-connect/xFrame.ai/actions/consolidate@main`, with `js: true`), which writes `docs/data/` through the `xframe/output` link, and runs `tools/check_data.py`. Any failure stops the run.
2. On a pull request that is all: it is the check a contribution has to pass, and nothing is published.
3. On `main`, and in a manual run on `main`, it publishes the runner's `docs/` to GitHub Pages with the official Pages actions, through the `github-pages` environment. Protection rules on that environment (Settings > Environments, such as required reviewers) can hold a deployment until someone approves it.

Pages must use "GitHub Actions" as its source (Settings > Pages); otherwise the publish step is skipped with a warning. The workflow commits nothing. Because `docs/data/` is generated fresh on each run, the consolidated data's change record holds only that run. Do not edit `docs/data/` by hand.

## Agents on the site (WebMCP)

`docs/continuous.html` offers every control people have as [WebMCP](https://webmachinelearning.github.io/webmcp/) tools, registered with `document.modelContext.registerTool()` once the data has loaded (and `navigator.modelContext` in older browsers). Each tool returns JSON text; an error comes back as `{"error": "..."}`. Page-changing tools return the page state afterwards, and the address updates as it does for people.

| Tool | Does | Changes the page |
| --- | --- | --- |
| `get_page_state` | The view, sort, map axes, search, fits, language and liked filters, the open model or record, the family the link limits the page to, the models shown, the study's topics and records, and every value each control accepts | No |
| `find_models` | Look up models by `text`, `kind`, `language`, `fits`, `max_parameters_m`, `streaming`, `license_commercial`, `license` (a kind of licence or a licence id) and `liked_only`, sorted and limited | No |
| `get_model` | One model's whole profile: identity, architecture, parameters, modalities and languages, limits, licence, weights, runtimes, results with their evidence, limitations, recommendations, sources | No |
| `compare_with_canary` | What replacing Canary-1B v2 with a model would change in micro-root, beside Canary's own figures | No |
| `get_topic` | One topic with its findings, their evidence, sources and the records they are about | No |
| `find_findings` | Look up findings by `text`, `topic`, `evidence`, `model_id`, `architecture_id`, `runtime_id`, `stage_id` and `metric_id` | No |
| `get_record` | An architecture, runtime, metric, quantization scheme, pipeline stage, system, benchmark or hardware record, with every finding about it | No |
| `open_record` | Open such a record, or a topic, full screen in the Study view | Yes |
| `set_view` | Timeline, orbit (with `centre`), grid or spectrum (with `sort`), map (with `down` and `across`), canary (the adjacent possible) or study | Yes |
| `search` | Type into the search box; empty text clears it | Yes |
| `set_fits_filter` | Pick in the Fits menu (Orange Pi 5B, laptop, GPU), or none | Yes |
| `set_language_filter` | Pick in the Language menu, or none | Yes |
| `set_licence_filter` | Pick a kind of licence (public domain, permissive, Creative Commons, copyleft, custom) or one licence in the Licence menu, or none | Yes |
| `set_liked_filter` | Show only liked models, or all | Yes |
| `like_model` | Like or unlike a model, as the green heart does | Yes, in this browser's local storage |
| `open_model` | Open a model full screen | Yes |
| `close_model` | Zoom back out | Yes |
| `focus_model` | Highlight a model and its links in the current view | Yes |
| `get_share_link` | The link Share or Copy link gives for a model | No |
| `set_zoom` | Zoom from 1 (everything) to 4 (closest) | Yes |

The read-only tools carry `readOnlyHint`; `find_models`, `get_model`, `compare_with_canary`, `get_topic`, `find_findings` and `get_record` also carry `untrustedContentHint`, because contributors write the text. No tool sends anything off the page.

When you add a control to the page, add its tool in the "Agents" block of `docs/continuous.html` and a row here.

## Git

- Work on a feature branch and push it; do not hand over patches.
- Do not add AI credit or attribution lines (such as `Co-Authored-By`) to commits or pull requests.
