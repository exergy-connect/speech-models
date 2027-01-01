# References

[sources.md](sources.md) lists every source the data and the pages cite, one anchor per source id, with the day it was read. It is generated from `xframe/data/sources.json` by `tools/build_pages.py`.

## Kinds of claim

Every figure and fact in this collection says what kind of claim it is. In the data, each result's `evidence` field holds it; on the pages, a label follows the claim.

| Label | Data value | Meaning |
|---|---|---|
| verified | source `verified: true` | Read in the cited source on the day given. It says what the source says, not that the source is right. |
| makers' claim | `published` | The model's makers, or a leaderboard, published the figure. |
| independent measurement | `independent` | A third party measured it. |
| measured on micro-root | `micro_root` | micro-root measured it on its own boards and fixtures. |
| estimate | `estimate` | Worked out in this collection, with the method stated beside it. A hypothesis until measured. |
| second-hand | source `verified: false` | Named by another source and not read. |

## Sources in order of preference

1. Original papers and technical reports.
2. Official model cards, repositories and documentation.
3. Technical benchmark reports and leaderboards, with their method.
4. Reproducible community evaluations, with their conditions.

Hugging Face pages were often read as stored copies; the source's note gives the copy's date where it matters. micro-root's documents are in a private repository and open only for its members.

Last verified: 2027-01-01
