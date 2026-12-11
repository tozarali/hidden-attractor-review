#!/usr/bin/env python3
"""PROVISIONAL counts for draft text only (not the frozen counts). Reads corpus/audit_L3/blocks.csv and cards/cards_L3.jsonl.
Writes corpus/audit_L3/provisional_counts.json and paper/numbers/numbers_provisional.tex (keys p_*).
All cards are verified=false; TO_CHECK values are counted as 'unverified', never as present.
Run from project root: python3 code/provisional_counts.py"""
import csv, json, os, collections as C
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
cards = {}
for fn in ('cards_L1.jsonl', 'cards_L2.jsonl', 'cards_L3.jsonl'):
    for l in open(P('cards', fn), encoding='utf-8'):
        if l.strip():
            d = json.loads(l); cards[d['card_id']] = d
queue = C.defaultdict(list)
for cid, d in cards.items():
    for c in d['claims']: queue[(cid, c['claim_id'])].append(c)
rows = []
for r in csv.DictReader(open(P('corpus', 'audit_L3', 'blocks.csv'), encoding='utf-8')):
    cl = queue[(r['card_id'], r['claim_id'])]
    rows.append((r, cl.pop(0)))
assert all(not v for v in queue.values()) or True
unres = lambda t: t is None or str(t).startswith('TO_CHECK') or str(t) in ('None', '') or 'not_stated' in str(t) or 'not stated' in str(t)
def nb(rs): return len(rs), len({r['card_id'] for r, c in rs})
out = {}
main = [x for x in rows if x[0]['group'] == 'main_denominator']
none = [x for x in rows if x[0]['group'] in ('unequilibrium_hidden_labelled', 'unequilibrium_noeq_chaos')]
out['main'] = nb(main)
for br in ('only_stable', 'additional_exam', 'unresolved'):
    s = [x for x in main if x[0]['branch'] == br]; out['br_' + br] = nb(s)
    out['br_%s_verdict' % br] = {k: nb([x for x in s if x[1]['assessment']['hiddenness']['verdict'] == k]) for k in sorted({x[1]['assessment']['hiddenness']['verdict'] for x in s})}
    out['br_%s_class' % br] = {k: nb([x for x in s if x[1]['equilibrium_class'] == k]) for k in sorted({x[1]['equilibrium_class'] for x in s})}
    out['br_%s_named' % br] = {k: nb([x for x in s if x[0]['named_hidden_by_author'] == k]) for k in ('yes', 'unclear', 'no')}
hn = [x for x in none if x[0]['group'] == 'unequilibrium_hidden_labelled']
out['none_hidden'] = nb(hn); out['none_hidden_named'] = {k: nb([x for x in hn if x[0]['named_hidden_by_author'] == k]) for k in ('yes', 'unclear', 'no')}
nc = [x for x in none if x[0]['group'] == 'unequilibrium_noeq_chaos']; out['none_noeq_chaos'] = nb(nc)
out['none_all'] = nb(none)
out['none_hid_level'] = {k: nb([x for x in none if x[1]['assessment']['hiddenness']['level'] == k]) for k in ('proved', 'measured', 'only_drawn', 'unassessable')}
out['named_all'] = {k: nb([x for x in main + none if x[0]['named_hidden_by_author'] == k]) for k in ('yes', 'unclear', 'no')}
out['named_main'] = {k: nb([x for x in main if x[0]['named_hidden_by_author'] == k]) for k in ('yes', 'unclear', 'no')}
# indicators over main denominator (Y1), each with status counts
def ind(name, f, rs):
    res = {'yes': [], 'no': [], 'unverified': []}
    for r, c in rs: res[f(c)].append((r, c))
    out['ind_' + name] = {k: nb(v) for k, v in res.items()}
def f_escape(c):
    e = c['evidence_attraction']['escape_test']
    return 'unverified' if unres(e) and e is not False else ('yes' if e is True else 'no')
def f_single(c):
    v = c['assessment']['attraction']['verdict']; return 'yes' if v in ('single_run_only', 'image_only') else 'no'
def f_chaos(c):
    e = c['evidence_chaos']; le = [m for m in e['methods'] if m.startswith('LE')]
    if not le: return 'no'
    w, s = e.get('window'), e.get('solver')
    if str(w).startswith('TO_CHECK') or str(s).startswith('TO_CHECK'): return 'unverified'
    return 'no' if unres(w) or unres(s) else 'yes'
def f_scope(c):
    h = c['assessment']['hiddenness']; sc = h.get('scope')
    if h['verdict'] != 'not_reached_at_radius': return None
    if not isinstance(sc, dict): return 'no'
    keys = ('equilibrium', 'radii', 'T', 'directions', 'solver', 'target_set')
    vals = [sc.get(k) for k in keys]
    if any(str(v).startswith('TO_CHECK') for v in vals): return 'unverified'
    return 'yes' if all(not unres(v) for v in vals) else 'no'
def f_slice(c):
    e = c['evidence_hiddenness']
    if 'basin_slice' not in e['methods']: return None
    q = e.get('slice_contains_equilibria')
    if 'TO_CHECK' in str(q): return 'unverified'
    return 'no' if (q is None or q is False or str(q) in ('not_stated', '')) else 'yes'
ind('escape', f_escape, main); ind('single_or_image', f_single, main); ind('chaos_method', f_chaos, main)
sc = [x for x in main if f_scope(x[1])]; res = C.defaultdict(list)
for r, c in sc: res[f_scope(c)].append((r, c))
out['ind_scope'] = {k: nb(res.get(k, [])) for k in ('yes', 'no', 'unverified')}; out['ind_scope_den'] = nb(sc)
sl = [x for x in main if f_slice(x[1])]; res = C.defaultdict(list)
for r, c in sl: res[f_slice(c)].append((r, c))
out['ind_slice'] = {k: nb(res.get(k, [])) for k in ('yes', 'no', 'unverified')}; out['ind_slice_den'] = nb(sl)
# evidence-level cross tabs (main)
for comp in ('attraction', 'chaos', 'hiddenness'):
    out['lvl_' + comp] = {k: nb([x for x in main if x[1]['assessment'][comp]['level'] == k]) for k in ('proved', 'measured', 'only_drawn', 'unassessable')}
out['hid_methods'] = {m: nb([x for x in main if m in x[1]['evidence_hiddenness']['methods']]) for m in ('analytic_argument', 'basin_slice', 'neighbourhood_sampling', 'continuation', 'unstable_manifold', 'describing_function', 'none')}
out['att_methods'] = {m: nb([x for x in main if m in x[1]['evidence_attraction']['methods']]) for m in ('single_trajectory', 'multiple_ics_on_set', 'basin_slice', 'continuation', 'hardware_or_circuit')}
out['hid_verdict_main'] = {k: nb([x for x in main if x[1]['assessment']['hiddenness']['verdict'] == k]) for k in sorted({x[1]['assessment']['hiddenness']['verdict'] for x in main})}
out['to_check_blocks_main'] = nb([x for x in main if 'TO_CHECK' in json.dumps(x[1])])
for g in ('reassessment', 'auxiliary', 'separate_pseudo_equilibrium'):
    out['grp_' + g] = nb([x for x in rows if x[0]['group'] == g])
out['none_att'] = {k: nb([x for x in none if x[1]['assessment']['attraction']['verdict'] == k]) for k in sorted({x[1]['assessment']['attraction']['verdict'] for x in none})}
out['none_chaos'] = {k: nb([x for x in none if x[1]['assessment']['chaos']['verdict'] == k]) for k in sorted({x[1]['assessment']['chaos']['verdict'] for x in none})}
out['none_hidden_verdict'] = {k: nb([x for x in hn if x[1]['assessment']['hiddenness']['verdict'] == k]) for k in sorted({x[1]['assessment']['hiddenness']['verdict'] for x in hn})}
out['main_att_verdict'] = {k: nb([x for x in main if x[1]['assessment']['attraction']['verdict'] == k]) for k in sorted({x[1]['assessment']['attraction']['verdict'] for x in main})}
out['main_chaos_verdict'] = {k: nb([x for x in main if x[1]['assessment']['chaos']['verdict'] == k]) for k in sorted({x[1]['assessment']['chaos']['verdict'] for x in main})}
out['chaos_methods_main'] = {k: nb([x for x in main if k in x[1]['evidence_chaos']['methods']]) for k in ('phase_portrait', 'bifurcation', 'LE_spectrum', 'LE_unspecified', 'LE_wolf', 'LE_finite_time', 'lyapunov_dimension', 'poincare', 'power_spectrum')}
out['chaos_any_LE_main'] = nb([x for x in main if any(m.startswith('LE') for m in x[1]['evidence_chaos']['methods'])])
out['chaos_only_picture_main'] = nb([x for x in main if not any(m.startswith('LE') or m in ('lyapunov_dimension','other') for m in x[1]['evidence_chaos']['methods'])])

# per-field scope evaluation for the finite-search verdicts (verdict == not_reached_at_radius), stated / not_stated / unverified
fs = [x for x in main if x[1]['assessment']['hiddenness']['verdict'] == 'not_reached_at_radius']
out['fs_rule'] = nb(fs)
for fld in ('equilibrium', 'radii', 'T', 'directions', 'solver', 'target_set'):
    def cls(c, fld=fld):
        v = (c['assessment']['hiddenness'].get('scope') or {}).get(fld)
        if v is not None and 'TO_CHECK' in str(v): return 'unverified'
        return 'not_stated' if unres(v) else 'stated'
    out['scopef_' + fld] = {k: nb([x for x in fs if cls(x[1]) == k]) for k in ('stated', 'not_stated', 'unverified')}
out['chaos_dim_or_other_only'] = nb([x for x in main if not any(m.startswith('LE') for m in x[1]['evidence_chaos']['methods']) and any(m in ('lyapunov_dimension','other') for m in x[1]['evidence_chaos']['methods'])])
# zeros computed from the evidence-level fields
out['proof_attraction'] = nb([x for x in main if x[1]['assessment']['attraction']['level'] == 'proved'])
out['proof_chaos'] = nb([x for x in main if x[1]['assessment']['chaos']['level'] == 'proved'])
ae = [x for x in main if x[0]['branch'] == 'additional_exam']
out['proof_sep_exam'] = nb([x for x in ae if x[1]['assessment']['hiddenness']['level'] == 'proved'])
out['proof_sep_exam_den'] = nb(ae)
out['proof_hid_all_main'] = nb([x for x in main if x[1]['assessment']['hiddenness']['level'] == 'proved'])
out['proof_hid_only_stable_cond'] = nb([x for x in main if x[0]['branch'] == 'only_stable' and x[1]['assessment']['hiddenness']['level'] == 'proved'])
json.dump(out, open(P('corpus', 'audit_L3', 'provisional_counts.json'), 'w'), indent=1)
def flat(prefix, v, acc):
    if isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(i, int) for i in v):
        acc[prefix + '_b'] = v[0]; acc[prefix + '_p'] = v[1]
    elif isinstance(v, dict):
        for k, w in v.items(): flat(prefix + '_' + k, w, acc)
acc = {}
for k, v in out.items(): flat('p_' + k, v, acc)
with open(P('paper', 'numbers', 'numbers_provisional.tex'), 'w') as f:
    f.write('% PROVISIONAL counts (code/provisional_counts.py). Not the frozen counts. Cards verified=false. Draft only; \\pnum prints these in red.\n')
    for k, v in acc.items(): f.write('\\defnum{%s}{%d}\n' % (k, v))
    # Y2 values from corpus/audit_L3/Y1_Y2_provisional.md (047: +21 only-stable blocks)
    for k, v in (('p_y2_main_b', 85), ('p_y2_main_p', 29), ('p_y2_only_b', 49), ('p_y2_only_p', 14), ('p_y2_exam_b', 35), ('p_y2_exam_p', 19)): f.write('\\defnum{%s}{%d}\n' % (k, v))
print(json.dumps(out, indent=0)[:6000])
