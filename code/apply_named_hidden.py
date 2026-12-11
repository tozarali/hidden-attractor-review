#!/usr/bin/env python3
"""Apply named_hidden_by_author decisions to cards (model-checked, NOT author-checked). Run: python3 code/apply_named_hidden.py [--write]
Decisions: manual file corpus/audit_L3/named_decisions.jsonl; otherwise auto-yes when the existing claim_verbatim (<=15 words, hidden-type block) is found in the paper text.
Every quote is re-verified against the paper text; failures are listed and NOT applied."""
import sys, os, json, csv, glob, collections, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_tables as ct
P = ct.P; DEN = ct.DEN_TYPES
final = list(csv.DictReader(open(P('corpus','L3_pull','L3_final_list.csv'), encoding='utf-8')))
dec = collections.defaultdict(list)
for l in open(P('corpus','audit_L3','named_decisions.jsonl'), encoding='utf-8'):
    if l.strip():
        d = json.loads(l); dec[d['card_id']].append(d)
files = {}; 
for f in ('cards_L1.jsonl','cards_L3.jsonl'):
    files[f] = [json.loads(l) for l in open(P('cards', f), encoding='utf-8') if l.strip()]
res = collections.Counter(); problems = []; applied = {}
for r in final:
    cid = r['card_id']
    card = next((d for f in files.values() for d in f if d['card_id'] == cid), None)
    t = ct.card_text(cid)
    for i, b in enumerate(card['claims']):
        m = next((d for d in dec.get(cid, []) if d['idx'] == '*' or i in d['idx']), None)
        if m: named, q, loc, how = m['named'], m['quote'], m['locator'], 'manual'
        elif b.get('claim_type') in DEN and b.get('claim_verbatim') and 'hidden' in b['claim_verbatim'].lower() and len(b['claim_verbatim'].split()) <= 15:
            named, q, loc, how = 'yes', b['claim_verbatim'], b.get('claim_locator'), 'auto_verbatim'
        else:
            problems.append((cid, i, 'no decision')); res['no_decision'] += 1; continue
        if t is None or ct.norm(q) not in t or len(q.split()) > 15:
            problems.append((cid, i, 'quote not verified: ' + q[:60])); res['quote_failed'] += 1; continue
        applied[(cid, i)] = (named, q, loc, how); res[how + ':' + named] += 1
print(dict(res)); print('problems', len(problems))
for p in problems: print(p)
if '--write' in sys.argv:
    for f in files:
        shutil.copy(P('cards', f), P('cards', f.replace('.jsonl', '.pre_named_hidden.bak.jsonl')))
        out = []
        for d in files[f]:
            for i, b in enumerate(d['claims']):
                a = applied.get((d['card_id'], i))
                if a:
                    named, q, loc, how = a
                    b['named_hidden_by_author'] = named
                    b['named_hidden_quote'] = q; b['named_hidden_locator'] = loc
                    b['named_hidden_status'] = 'model_checked_quote_in_text; not author-verified'
                    if not b.get('claim_verbatim') or ct.norm(b['claim_verbatim']) not in (ct.card_text(d['card_id']) or ''):
                        b['claim_verbatim_prev'] = b.get('claim_verbatim'); b['claim_verbatim'] = q
                        b['claim_locator_prev'] = b.get('claim_locator'); b['claim_locator'] = loc
            out.append(d)
        open(P('cards', f), 'w', encoding='utf-8').write('\n'.join(json.dumps(d, ensure_ascii=False) for d in out) + '\n')
    print('written')
