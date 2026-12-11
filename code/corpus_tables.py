#!/usr/bin/env python3
"""L3 verification audit and (later) counting. Run from the project root:
    python3 code/corpus_tables.py --audit
Audit mode writes corpus/audit_L3/{papers.csv,blocks.csv,issues.csv,summary.md}. It produces NO table counts for F4/T3-T5.
Counting mode is refused until the audit has no blocking issues (--count requires --force-after-audit).
Inputs: corpus/L3_pull/L3_final_list.csv, eligibility.csv, ft_eligibility_L3.csv, cards/cards_L{1,2,3}.jsonl,
        cards/verification_ledger.csv, cards/_txt_L3/*.txt (or pdftotext of literatur/**/{card_id}_*.pdf).
"""
import csv, json, glob, os, re, subprocess, sys, hashlib, collections
from fractions import Fraction
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
DEN_TYPES = {'hidden_chaotic', 'coexisting_hidden', 'hidden_transient_chaos', 'hidden_sna'}
NAMED = {'yes', 'no', 'unclear'}
OUT = P('corpus', 'audit_L3')

def norm(s):
    s = s.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('’', "'").replace('‘', "'")
    s = s.replace('“', '"').replace('”', '"').replace('‐', '-').replace('‑', '-').replace('–', '-')
    return re.sub(r'[^a-z0-9]', '', s.lower())

def load_cards():
    cards = {}
    for f in ('cards_L1.jsonl', 'cards_L2.jsonl', 'cards_L3.jsonl'):
        for l in open(P('cards', f), encoding='utf-8'):
            if l.strip():
                d = json.loads(l); cards[d['card_id']] = (d, f)
    return cards

_textcache = {}
def card_text(cid):
    if cid in _textcache: return _textcache[cid]
    t = None
    f = P('cards', '_txt_L3', cid + '.txt')
    if os.path.exists(f): t = open(f, encoding='utf-8', errors='ignore').read()
    else:
        pdfs = glob.glob(P('literatur', '**', cid + '_*.pdf'), recursive=True)
        if pdfs:
            try: t = subprocess.run(['pdftotext', pdfs[0], '-'], capture_output=True, text=True).stdout
            except Exception: t = None
    _textcache[cid] = norm(t) if t else None
    return _textcache[cid]

def block_in_denominator(b):
    s = b.get('system') or {}
    why = []
    if b.get('claim_origin') != 'original': why.append('not_original:' + str(b.get('claim_origin')))
    if b.get('claim_type') not in DEN_TYPES: why.append('type:' + str(b.get('claim_type')))
    if s.get('dimension') != 3 or s.get('autonomous') is not True or s.get('order') != 'integer': why.append('system_criteria')
    if b.get('equilibrium_class') == 'none': why.append('noeq_group')
    return (not why), why

def block_group(b):
    ind, why = block_in_denominator(b)
    if ind: return 'main_denominator'
    if b.get('claim_origin') != 'original': return 'reassessment'
    if b.get('branch_override') == 'separate_pseudo_equilibrium': return 'separate_pseudo_equilibrium'
    if b.get('equilibrium_class') == 'none' and b.get('claim_type') == 'no_equilibrium_chaos': return 'unequilibrium_noeq_chaos'
    if b.get('equilibrium_class') == 'none' and b.get('claim_type') in DEN_TYPES: return 'unequilibrium_hidden_labelled'
    return 'auxiliary'

def main(audit=True):
    os.makedirs(OUT, exist_ok=True)
    final = list(csv.DictReader(open(P('corpus', 'L3_pull', 'L3_final_list.csv'), encoding='utf-8')))
    elig = {r['openalex_id']: r for r in csv.DictReader(open(P('corpus', 'L3_pull', 'eligibility.csv'), encoding='utf-8'))}
    ft = {r['doi'].lower(): r for r in csv.DictReader(open(P('corpus', 'L3_pull', 'ft_eligibility_L3.csv'), encoding='utf-8'))}
    led = list(csv.DictReader(open(P('cards', 'verification_ledger.csv'), encoding='utf-8')))
    cards = load_cards()
    issues, prow, brow = [], [], []
    def issue(paper, block, field, text, severity='verify'):
        issues.append(dict(paper=paper, block=block, field=field, issue=text, severity=severity))
    seen_cards = set()
    for r in final:
        cid = r['card_id']; seen_cards.add(cid)
        c = cards.get(cid)
        if not c: issue(cid, '', 'card', 'no card found for final-list paper', 'blocking'); continue
        d, src = c
        e = elig.get(r['openalex_id'])
        if not e: issue(cid, '', 'eligibility', 'no eligibility.csv record for OpenAlex id', 'blocking')
        elif e['eligible'] != 'yes': issue(cid, '', 'eligibility', 'eligibility.csv says ' + e['eligible'], 'blocking')
        f = ft.get(r['doi'].lower())
        basis = ''
        if f: basis = 'full-text gate: %s (%s)' % (f['eligible'], f['evidence_page'])
        elif r['layer_overlap'] == 'L1':
            c0 = [b for b in d.get('claims', []) if b.get('claim_origin') == 'original']
            ok = d.get('peer_reviewed') and c0 and all((b['system'].get('dimension') == 3 and b['system'].get('autonomous') is True and b['system'].get('order') == 'integer') for b in c0)
            basis = 'via L1 card %s: peer-reviewed research article, original hidden claim, 3D autonomous integer system' % cid if ok else 'L1 card present but criteria not confirmed'
            if not ok: issue(cid, '', 'eligibility_basis', basis, 'blocking')
        if r['entry_route'] == 'initial' and not f: pass
        if f and f['eligible'] != 'yes': issue(cid, '', 'full_text_gate', 'ft_eligibility says %s (%s)' % (f['eligible'], f['reason_code']), 'blocking')
        if not r.get('card_id'): issue(cid, '', 'card_id', 'missing', 'blocking')
        lrows = [x for x in led if x['card_id'] == cid]
        auth = sum(1 for x in lrows if x.get('author_check_status') == 'author_personal_documented')
        if not d.get('verified'): issue(cid, '', 'card.verified', 'card not verified (verified=false); ledger rows: %d, author-documented: %d' % (len(lrows), auth))
        nden = nre = nno = naux = 0; blocks = d.get('claims', []); gcount = collections.Counter()
        for b in blocks:
            ind, why = block_in_denominator(b)
            grp = block_group(b); gcount[grp] += 1
            cl = b['claim_id']
            nden += ind; nre += b.get('claim_origin') == 'published_reassessment'
            nno += 'noeq_group' in why and b.get('claim_origin') == 'original' and b.get('claim_type') in DEN_TYPES
            naux += (b.get('claim_origin') == 'original' and b.get('claim_type') not in DEN_TYPES)
            need = []
            nh = b.get('named_hidden_by_author')
            if nh not in NAMED: need.append('named_hidden_by_author missing')
            vb, loc = b.get('claim_verbatim'), b.get('claim_locator')
            if not vb: need.append('claim_verbatim missing')
            if not loc: need.append('claim_locator missing')
            t = card_text(cid)
            found = 'no_text' if t is None else ('yes' if vb and norm(vb) in t else 'no')
            if found == 'no': need.append('claim_verbatim not found in paper text')
            if found == 'no_text': need.append('paper text unavailable for verbatim check')
            if len((vb or '').split()) > 15: need.append('verbatim > 15 words')
            a = (b.get('assessment') or {}).get('hiddenness') or {}
            if not a.get('verdict'): need.append('hiddenness verdict missing')
            if not b.get('equilibrium_class') or b.get('equilibrium_class') == 'unknown': need.append('equilibrium_class unknown')
            eq = b.get('equilibria') or {}
            if eq.get('checked_by_coder') is not True: need.append('equilibria not checked by coder')
            if 'TO_CHECK' in json.dumps(b, ensure_ascii=False): need.append('TO_CHECK flag in block (unverified field; reported separately under the T5 rule)')
            proposed = 'yes' if (vb and 'hidden' in vb.lower() and found == 'yes') else ''
            sy = b.get('system') or {}
            scope_ok = all(sy.get(k) is not None for k in ('dimension', 'autonomous', 'order', 'equations_locator'))
            named_ok = nh in NAMED and found == 'yes' or (nh in NAMED and b.get('named_hidden_quote') and t is not None and norm(b['named_hidden_quote']) in t)
            class_ok = b.get('equilibrium_class') not in (None, 'unknown') and eq.get('checked_by_coder') is True and b.get('branch_override') != 'unresolved'
            verdict_ok = bool(a.get('verdict') and a.get('level') and a.get('basis'))
            open_for = []
            if not scope_ok: open_for.append('denominator entry')
            if not named_ok: open_for.append('T3 named_hidden')
            if not class_ok: open_for.append('F4/T3 branch' + (' (override: %s)' % b['branch_override'] if b.get('branch_override') else ''))
            if not verdict_ok: open_for.append('T3/T4 verdict')
            for n in need: issue(cid, cl, n.split(' ')[0], n, 'unverified_reported' if (n.startswith('TO_CHECK') or n.startswith('equilibria not checked')) else 'verify')
            ec = b.get('equilibrium_class'); br = b.get('branch_override') or {'none':'none','isolated_all_stable':'only_stable','isolated_with_unstable':'additional_exam','curve':'additional_exam','surface':'additional_exam','mixed':'additional_exam'}.get(ec,'unresolved')
            brow.append(dict(card_id=cid, claim_id=cl, origin=b.get('claim_origin'), claim_type=b.get('claim_type'), eq_class=b.get('equilibrium_class'),
                             in_denominator='Y' if ind else 'N', not_in_denominator_because=';'.join(why), named_hidden_by_author=nh or '',
                             proposed_named=proposed, claim_verbatim=vb or '', claim_locator=loc or '', verbatim_in_text=found,
                             group=grp, scope_ok=scope_ok, named_ok=bool(named_ok), class_ok=class_ok, verdict_ok=verdict_ok, indicators_open='; '.join(open_for), branch=br, hiddenness_verdict=a.get('verdict', ''), needs='; '.join(need)))
        if nden == 0: issue(cid, '', 'denominator', 'zero blocks enter the original-claim denominator (%d blocks in card)' % len(blocks), 'info')
        prow.append(dict(order=r['order'], card_id=cid, openalex_id=r['openalex_id'], doi=r['doi'], entry_route=r['entry_route'], card_file=src,
                         eligibility_yes='Y' if e and e['eligible'] == 'yes' else 'N', ft_gate=(f['eligible'] if f else ('via_L1_card' if basis.startswith('via L1') else 'not_in_ft_file')),
                         card_verified=d.get('verified'), blocks_total=len(blocks), blocks_denominator=nden, blocks_reassessment=nre,
                         blocks_noeq_group=nno, blocks_aux=naux, main_denominator_contribution=gcount['main_denominator'], unequil_hidden_labelled=gcount['unequilibrium_hidden_labelled'], unequil_noeq_chaos=gcount['unequilibrium_noeq_chaos'], pseudo_separate=gcount['separate_pseudo_equilibrium'], reassessment=gcount['reassessment'], auxiliary=gcount['auxiliary'], zero_main_contribution='YES' if gcount['main_denominator']==0 else '', eligibility_basis=basis, ledger_rows=len(lrows), ledger_author_documented=auth))
    # consistency: L3-sampled cards not in final list
    for cid, (d, src) in cards.items():
        if src == 'cards_L3.jsonl' and cid not in seen_cards:
            issue(cid, '', 'final_list', 'L3 card not in final list (excluded; blocks not counted)', 'info')
    for name, rows in (('papers.csv', prow), ('blocks.csv', brow), ('issues.csv', issues)):
        if rows:
            w = csv.DictWriter(open(os.path.join(OUT, name), 'w', encoding='utf-8', newline=''), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    # Y1/Y2 (provisional, block counts only)
    y1 = sum(int(p['blocks_denominator']) for p in prow)
    y2extra = 0
    note = ''
    exact_047 = P('corpus', 'audit_L3', 'Y2_047_exact.csv')
    if 'L3-H2-047' in seen_cards and os.path.exists(exact_047):
        with open(exact_047, encoding='utf-8', newline='') as stream:
            systems = list(csv.DictReader(stream))
        if len(systems) == 23 and {r['system'] for r in systems} == {f'SEa{i}' for i in range(1, 24)}:
            y2extra = sum(
                r['in_Y1'] == 'False' and all(Fraction(r[k]) > 0 for k in
                    ('a1', 'a2', 'a3', 'a1_a2_minus_a3'))
                for r in systems
            )
            note = 'L3-H2-047: added systems from Tables 1–2 and the collective statement on p. 9, with an exact equilibrium-class check per system.'
        else:
            note = 'L3-H2-047: incomplete system list; no Y2 increment calculated.'
    ck = hashlib.sha256(b''.join(open(P('cards', f), 'rb').read() for f in ('cards_L1.jsonl', 'cards_L2.jsonl', 'cards_L3.jsonl'))).hexdigest()
    cnt = collections.Counter(i['severity'] for i in issues)
    fieldc = collections.Counter(i['field'] for i in issues)
    with open(os.path.join(OUT, 'summary.md'), 'w', encoding='utf-8') as s:
        s.write('# L3 audit (no table counts)\n\ncards sha256: %s\n\n' % ck)
        s.write('papers in final list: %d; cards found: %d\n' % (len(final), len(prow)))
        s.write('papers with zero denominator blocks: %s\n\n' % ', '.join(p['card_id'] for p in prow if p['blocks_denominator'] == 0))
        s.write('issues by severity: %s\n\nissues by field: %s\n\n' % (dict(cnt), dict(fieldc)))
        s.write('papers with cards verified: %d of %d\n' % (sum(1 for p in prow if p['card_verified']), len(prow)))
        s.write('blocks in cards of final list: %d; denominator blocks (provisional, unverified): %d\n' % (sum(p['blocks_total'] for p in prow), y1))
        s.write('named_hidden_by_author filled: %d of %d blocks\n' % (sum(1 for b in brow if b['named_hidden_by_author'] in NAMED), len(brow)))
        gtot = collections.Counter(b['group'] for b in brow)
        s.write('block groups (provisional): %s\n' % dict(gtot))
        zero = [p for p in prow if p['zero_main_contribution'] == 'YES']
        s.write('papers with ZERO contribution to the main T3/T4 denominator (%d): ' % len(zero) + '; '.join('%s [noeq-hidden %s, noeq-chaos %s, pseudo %s, reassess %s, aux %s]' % (p['card_id'], p['unequil_hidden_labelled'], p['unequil_noeq_chaos'], p['pseudo_separate'], p['reassessment'], p['auxiliary']) for p in zero) + '\n')
        s.write('eligibility basis recorded for %d of %d papers\n' % (sum(1 for p in prow if p['eligibility_basis'] and p['eligibility_yes'] == 'Y'), len(prow)))
        md = [b for b in brow if b['group'] == 'main_denominator']
        s.write('main-denominator blocks (%d): scope fields present %d, naming excerpt matched in source text %d, resolved equilibrium class with a recorded check %d, verdict basis present %d; all four checks pass %d\n' % (len(md), sum(1 for b in md if b['scope_ok']), sum(1 for b in md if b['named_ok']), sum(1 for b in md if b['class_ok']), sum(1 for b in md if b['verdict_ok']), sum(1 for b in md if b['scope_ok'] and b['named_ok'] and b['class_ok'] and b['verdict_ok'])))
        for b in md:
            if b['indicators_open']: s.write('  OPEN %s | %s | %s\n' % (b['card_id'], b['claim_id'][-28:], b['indicators_open']))
        s.write('Y1 denominator blocks (provisional): %d; Y2 adds %d blocks. %s\n' % (y1, y2extra, note))
    print(open(os.path.join(OUT, 'summary.md'), encoding='utf-8').read())

if __name__ == '__main__':
    if '--audit' in sys.argv: main()
    else: sys.exit('Counting mode is not enabled. Run with --audit; counts are produced only after the audit closes.')
