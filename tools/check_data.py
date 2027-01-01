#!/usr/bin/env python3
"""Check the speech-model data beyond what the xFrame consolidator validates.

- every foreign key resolves (the consolidator checks types, not that the target exists);
- every model cites at least one source, and every result, runtime and architecture source exists;
- a figure marked 'micro_root' cites a micro-root source, and a micro-root source is cited only
  by micro-root figures or records;
- every source that is marked verified has an address and the day it was read;
- every alternative points at a model, and the baseline ('in_use') is exactly one;
- published dates are whole days.

Usage: python3 tools/check_data.py [xframe/data]
"""
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else 'xframe/data')
data = {}
for p in sorted(root.rglob('*.json')):
    for ent, recs in json.loads(p.read_text()).items():
        data.setdefault(ent, []).extend(recs)
PK = {'organization': 'organization_id', 'family': 'family_id', 'license': 'license_id', 'language': 'language_id',
      'architecture': 'architecture_id', 'runtime': 'runtime_id', 'benchmark': 'benchmark_id', 'hardware': 'hardware_id',
      'source': 'source_id', 'model': 'model_id', 'alternative': 'alternative_id'}
ids = {e: {r[k] for r in data.get(e, [])} for e, k in PK.items()}
problems = []
def need(ent, value, where):
    if value is not None and value not in ids[ent]:
        problems.append(f'{where}: no {ent} {value!r}')
DAY = re.compile(r'^\d{4}-\d{2}-\d{2}$')
for e, k in PK.items():
    seen = [r[k] for r in data.get(e, [])]
    for dup in {x for x in seen if seen.count(x) > 1}:
        problems.append(f'{e} {dup!r} is defined twice')
for f in data.get('family', []):
    need('organization', f['organization_id'], f"family {f['family_id']}")
for a in data.get('architecture', []):
    for s in a.get('sources', []): need('source', s, f"architecture {a['architecture_id']}")
micro = {s['source_id'] for s in data.get('source', []) if s['kind'] == 'micro_root'}
for m in data.get('model', []):
    w = f"model {m['model_id']}"
    need('family', m['family_id'], w); need('license', m['license_id'], w); need('architecture', m['architecture_id'], w)
    if not m.get('sources'): problems.append(f'{w}: no sources')
    for s in m.get('sources', []): need('source', s, w)
    for l in m.get('languages', []): need('language', l, w)
    for r in m.get('runtimes', []):
        need('runtime', r['runtime_key']['runtime_id'], w); need('source', r.get('source_id'), w)
    for r in m.get('results', []):
        p = f"{w} result {r['result_key']['position']}"
        need('benchmark', r.get('benchmark_id'), p); need('hardware', r.get('hardware_id'), p); need('source', r['source_id'], p)
        if (r['evidence'] == 'micro_root') != (r['source_id'] in micro):
            problems.append(f"{p}: evidence {r['evidence']} with source {r['source_id']}")
    if m['about'].get('released') and not DAY.match(m['about']['released']):
        problems.append(f'{w}: released is not a day')
for s in data.get('source', []):
    if s['verified'] and not (s.get('link', {}).get('url') and s['link'].get('accessed')):
        problems.append(f"source {s['source_id']}: verified without an address and the day it was read")
alts = data.get('alternative', [])
for a in alts: need('model', a['model_id'], f"alternative {a['alternative_id']}")
if sum(a['status'] == 'in_use' for a in alts) != 1:
    problems.append('there must be exactly one alternative in use (the baseline)')
for p in problems: print(p)
print(f"{len(data.get('model', []))} models, {len(data.get('source', []))} sources, {len(alts)} alternatives: "
      + (f'{len(problems)} problems' if problems else 'no problems'))
sys.exit(1 if problems else 0)
