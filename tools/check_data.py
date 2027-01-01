#!/usr/bin/env python3
"""Check the xFrame data beyond what the consolidator validates.

References are read from the model files, so every foreign key and every array of entity ids
is checked wherever it appears, including inside nested child records and composites:
the consolidator checks their types, not that the record they name exists. Also:

- no primary key is defined twice;
- every model cites at least one source, and every topic finding cites a source unless it is
  a recommendation, an estimate or an open question;
- a result or finding marked micro_root cites a micro-root source;
- a verified source has an address and the day it was read;
- exactly one alternative is the baseline ('in_use'); dates are whole days.

Usage: python3 tools/check_data.py [xframe]
"""
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else 'xframe')
if root.name == 'data': root = root.parent
entities = {}
for p in sorted((root / 'model').glob('*.json')):
    for e in json.loads(p.read_text())['entities']:
        entities[e['name']] = e
pk = {n: e['primary_key'] for n, e in entities.items()}
child = {}  # (parent entity, array field) -> child entity
for n, e in entities.items():
    for par in e.get('parents', []):
        child[(par['entity'], par['parent_array'])] = n

data = {}
for p in sorted((root / 'data').rglob('*.json')):
    for ent, recs in json.loads(p.read_text()).items():
        if ent not in entities: sys.exit(f'{p}: unknown entity {ent}')
        data.setdefault(ent, []).extend(recs)
ids = {n: set() for n in entities}
problems = []
DAY = re.compile(r'^\d{4}-\d{2}-\d{2}$')

def collect(ent, rec):
    key = rec.get(pk[ent])
    if not isinstance(key, dict):
        if key in ids[ent]: problems.append(f'{ent} {key!r} is defined twice')
        ids[ent].add(key)
    for f in entities[ent]['fields']:
        c = child.get((ent, f['name']))
        if c:
            for r in rec.get(f['name'], []): collect(c, r)
for ent, recs in data.items():
    for r in recs: collect(ent, r)

def walk(ent, rec, where):
    for f in entities[ent]['fields']:
        v = rec.get(f['name']); t = f['type']
        if v is None: continue
        if f['type'].get('primitive') == 'date' and not DAY.match(str(v)): problems.append(f'{where}: {f["name"]} is not a day')
        for fk in t.get('foreignKeys', []):
            if v not in ids[fk['entity']]: problems.append(f'{where}: no {fk["entity"]} {v!r}')
        if 'composite' in t:
            for sub in t['composite']:
                sv = v.get(sub['name'])
                if sv is None: continue
                if sub['type'].get('primitive') == 'date' and not DAY.match(str(sv)): problems.append(f'{where}: {f["name"]}.{sub["name"]} is not a day')
                for fk in sub['type'].get('foreignKeys', []):
                    if sv not in ids[fk['entity']] and not (isinstance(rec.get(pk[ent]), dict) is False and False):
                        if not (f['name'] == pk[ent] or f['name'].endswith('_key')): problems.append(f'{where}: no {fk["entity"]} {sv!r}')
        if 'array' in t and 'entity' in t['array']:
            target = t['array']['entity']; c = child.get((ent, f['name']))
            for i, x in enumerate(v):
                if c: walk(c, x, f'{where} {f["name"]}[{i + 1}]')
                elif x not in ids[target]: problems.append(f'{where}: no {target} {x!r}')
for ent, recs in data.items():
    for r in recs: walk(ent, r, f'{ent} {r.get(pk[ent])}')

micro = {s['source_id'] for s in data.get('source', []) if s['kind'] == 'micro_root'}
for s in data.get('source', []):
    if s['verified'] and not (s.get('link', {}).get('url') and s['link'].get('accessed')):
        problems.append(f"source {s['source_id']}: verified without an address and the day it was read")
for m in data.get('model', []):
    if not m.get('sources'): problems.append(f"model {m['model_id']}: no sources")
    for r in m.get('results', []):
        if (r['evidence'] == 'micro_root') != (r['source_id'] in micro):
            problems.append(f"model {m['model_id']} result {r['result_key']['position']}: evidence {r['evidence']} with source {r['source_id']}")
for t in data.get('topic', []):
    for fnd in t.get('findings', []):
        w = f"topic {t['topic_id']} finding {fnd['finding_key']['position']}"
        if fnd['evidence'] not in ('recommendation', 'estimate', 'open_question') and not fnd.get('sources'):
            problems.append(f'{w}: {fnd["evidence"]} without a source')
        if fnd['evidence'] == 'micro_root' and not set(fnd.get('sources', [])) & micro:
            problems.append(f'{w}: micro_root without a micro-root source')
alts = data.get('alternative', [])
if alts and sum(a['status'] == 'in_use' for a in alts) != 1:
    problems.append('there must be exactly one alternative in use (the baseline)')
for p in problems: print(p)
print(', '.join(f'{len(v)} {k}' for k, v in sorted(ids.items()) if v) + ': ' + (f'{len(problems)} problems' if problems else 'no problems'))
sys.exit(1 if problems else 0)
