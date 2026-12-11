#!/usr/bin/env python3
"""F4 (sampling flow + branches) and F5 (evidence types) from PROVISIONAL counts.
Reads corpus/audit_L3/provisional_counts.json and paper/numbers/numbers_flow.tex.
Writes paper/figures/pdf/F4_sampling_branches.pdf and F5_evidence_types.pdf.
Run from the project root: python3 paper/figures/code/F4_F5_provisional.py"""
import json, os, re
import matplotlib
matplotlib.use('pdf')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
o = json.load(open(os.path.join(ROOT, 'corpus/audit_L3/provisional_counts.json')))
f = {m.group(1): int(m.group(2)) for m in re.finditer(r'\\defnum\{(flow_\w+)\}\{(\d+)\}', open(os.path.join(ROOT, 'paper/numbers/numbers_flow.tex')).read())}
OUT = os.path.join(ROOT, 'paper/figures/pdf')
BLUE, ORANGE, GREEN, VERM, GREY, SKY, PINK, YEL = '#0072B2', '#E69F00', '#009E73', '#D55E00', '#999999', '#56B4E9', '#CC79A7', '#F0E442'
plt.rcParams.update({'font.size': 8, 'font.family': 'DejaVu Sans'})
def bp(counts):
    blocks, papers = counts
    block_label = 'block' if blocks == 1 else 'blocks'
    paper_label = 'paper' if papers == 1 else 'papers'
    return f'{blocks} {block_label} ({papers} {paper_label})' 

# ---------------- F4
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.6, 5.0), gridspec_kw={'width_ratios': [1.35, 1.1]})
a1.set_xlim(0, 14); a1.set_ylim(0, 10.5); a1.axis('off')
def box(ax, x, y, w, h, t, fc='#EEF3F8', ec=BLUE):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.15', fc=fc, ec=ec, lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=7.2)
box(a1, 0.2, 9.0, 6.4, 0.8, 'OpenAlex pull, 10 Dec 2026\n%d records' % f['flow_pull'])
box(a1, 0.2, 7.4, 6.4, 0.9, 'Candidate pool (title and abstract)\n%d = %d clear + %d conditional' % (f['flow_cand'], f['flow_cand_sure'], f['flow_cand_cond']))
box(a1, 0.2, 5.9, 6.4, 0.8, 'Seeded random draw\nfirst %d of the pool' % f['flow_draw'])
box(a1, 0.2, 4.2, 6.4, 0.9, 'Full-text gate and access\n%d remain' % f['flow_left'])
box(a1, 0.2, 2.4, 6.4, 0.9, 'Reserves in order: %d examined\n%d entered' % (f['flow_res_used'], f['flow_res_in']))
box(a1, 0.2, 0.5, 6.4, 0.9, 'Analysed set: %d papers\n(%d + %d)' % (f['flow_final'], f['flow_left'], f['flow_res_in']), fc='#FDF1DC', ec=ORANGE)
for y0, y1 in [(9.0, 8.3), (7.4, 6.7), (5.9, 5.1), (4.2, 3.3), (2.4, 1.4)]:
    a1.annotate('', xy=(3.4, y1), xytext=(3.4, y0), arrowprops=dict(arrowstyle='->', lw=0.8, color='#444'))
def side(y, t): a1.text(6.9, y, t, va='center', fontsize=6.8, color=VERM)
side(8.65, 'excluded at title and abstract: %d' % f['flow_excl'])
side(5.45, '')
side(3.75, 'eligibility drops %d\naccess losses %d' % (f['flow_elig_drop'], f['flow_access_drop']))
side(1.95, 'eligibility %d, access %d\n(%d new, %d already in backbone)' % (f['flow_res_elig'], f['flow_res_access'], f['flow_res_new'], f['flow_res_overlap']))
a1.text(0.2, 10.4, 'Sampling flow (record counts)', fontsize=8, fontweight='bold', va='top')
# right panel
rows = [('No equilibrium', o['none_hidden'], [(o['none_hidden'][0], SKY)]),
        ('Only stable equilibria', o['br_only_stable'], [(o['br_only_stable'][0], GREEN)]),
        ('Additional examination', o['br_additional_exam'], [(o['br_additional_exam_class']['isolated_with_unstable'][0], VERM), (o['br_additional_exam_class']['curve'][0], ORANGE), (o['br_additional_exam_class']['mixed'][0], YEL)]),
        ('Unresolved', o['br_unresolved'], [(o['br_unresolved'][0], GREY)])]
for i, (name, v, segs) in enumerate(rows):
    y = len(rows) - 1 - i; left = 0
    for n, c in segs:
        a2.barh(y, n, left=left, color=c, edgecolor='white', height=0.55); left += n
    a2.text(left + 0.6, y, bp(v), va='center', fontsize=7.4)
a2.set_yticks(range(len(rows))); a2.set_yticklabels([r[0] for r in rows][::-1])
a2.set_xlim(0, 62); a2.set_xlabel('claim blocks'); a2.spines[['top', 'right']].set_visible(False)
a2.set_title('Branches (mutually exclusive); main denominator = last three: %s' % bp(o['main']), fontsize=7.6, loc='left')
from matplotlib.patches import Patch
a2.legend(handles=[Patch(color=VERM, label='isolated unstable'), Patch(color=ORANGE, label='curve of equilibria'), Patch(color=YEL, label='mixed')], loc='lower right', fontsize=6.8, frameon=False, title='Additional examination, by class', title_fontsize=6.8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'F4_sampling_branches.pdf')); plt.close(fig)

# ---------------- F5
cmp_ = [('Attraction', [('single run or picture', o['ind_single_or_image']['yes'][0], GREY), ('finite-time support', o['main_att_verdict']['finite_time_support'][0], SKY), ('escape observed', o['main_att_verdict']['escape_observed'][0], BLUE)]),
        ('Chaos', [('picture only', o['chaos_only_picture_main'][0], GREY), ('exponent or spectrum', o['chaos_any_LE_main'][0], SKY), ('dimension or other only', o['chaos_dim_or_other_only'][0], BLUE)]),
        ('Hiddenness', [('conditional analytic argument', o['hid_verdict_main']['conditional_on_attraction'][0], GREEN), ('basin examination, finite search', o['hid_verdict_main']['not_reached_at_radius'][0], VERM), ('picture only', o['hid_verdict_main']['image_only'][0], GREY), ('indeterminate', o['hid_verdict_main']['indeterminate'][0], '#DDDDDD')])]
fig, ax = plt.subplots(figsize=(8.6, 2.9))
for i, (name, segs) in enumerate(cmp_):
    y = len(cmp_) - 1 - i; left = 0
    for lab, n, c in segs:
        ax.barh(y, n, left=left, color=c, edgecolor='white', height=0.6)
        if n >= 3: ax.text(left + n / 2, y, str(n), ha='center', va='center', fontsize=7.5, color='white' if c in (BLUE, GREEN, VERM) else 'black')
        left += n
ax.set_yticks(range(len(cmp_))); ax.set_yticklabels([c[0] for c in cmp_][::-1]); ax.set_xlim(0, 64); ax.set_xlabel('claim blocks of the main denominator (%d blocks, %d papers)' % tuple(o['main']))
ax.spines[['top', 'right']].set_visible(False)
labs = {}
for _, segs in cmp_:
    for lab, n, c in segs: labs.setdefault(lab, c)
ax.legend(handles=[Patch(color=c, label=l) for l, c in labs.items()], ncol=3, fontsize=6.6, frameon=False, loc='upper center', bbox_to_anchor=(0.5, -0.28))
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'F5_evidence_types.pdf')); plt.close(fig)
print('ok')
