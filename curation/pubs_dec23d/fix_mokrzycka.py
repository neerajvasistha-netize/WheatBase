"""Mokrzycka et al. (2022) Int J Mol Sci 23:15321 (atlas source EX_10_3390_IJMS232315321).
The 357 earlier records were literature markers copied from the comparison table (Table S7 B) with a placeholder trait; they are replaced by the
paper's own DArTseq associations listed in Tables S7 A (PH) and S7 B (KN, KW, TKW), with the trait names defined in the paper (Methods 4.2)."""
import re, collections, copy, openpyxl
from lib import *
SRC = 'EX_10_3390_IJMS232315321'
XL = '/mnt/user-data/uploads/53e4e040-Table_S7._Associations_for_phenotypic_traits_vs_associations_published_in_literature.xlsx'
TR = {'PH': ('Plant height', 'Plant height (PH)', 'plant height (cm; mean height of the plants of a plot)'),
      'KN': ('Grain number per spike', 'Number of kernels per spike (KN)', 'number of kernels per spike (10 spikes per plot)'),
      'KW': ('Grain weight per spike', 'Weight of kernels per spike (KW)', 'weight of kernels per spike (g; 10 spikes per plot)'),
      'TKW': ('Thousand grain weight', 'Thousand kernel weight (TKW)', 'thousand kernel weight (mean of three samples of 100 kernels per plot)')}
POP = ('Population: association panel of 509 wheat varieties and breeding lines (277 European varieties and 232 advanced breeding lines), DArTseq 1.0 (13,499 SNPs), '
       'field trials in 2017/18 and 2018/19 at four stations in Poland (eight environments). Mixed-model GWAS with the genotype x environment interaction, '
       'Benjamini-Hochberg corrected P < 0.05 and allelic effect in the extreme 2% percentile of the effect distribution (Table S3 of the paper, not supplied). ')
def sid(m): return re.sub(r'[^A-Za-z0-9_.-]', '_', m)
def run(S, rep):
    old = S.src(SRC); assert len(old) == 357, len(old)
    base = copy.deepcopy(next(r for fn, r in old if 'seed_ex21' in fn))
    for k in ('start', 'end', 'peak', 'asm', 'stat', 'pve', 'trait', 'trait_kind', 'note', 'evidence'): base.pop(k, None)
    ids = sorted({r['id'] for fn, r in old})
    for i in ids: S.remove(i)
    rep['mok_removed'] = len(ids)
    wb = openpyxl.load_workbook(XL, read_only=True)
    A = list(wb['Table S7 A'].iter_rows(values_only=True)); B = list(wb['Table S7 B'].iter_rows(values_only=True))
    out = []
    last = {}
    ph = collections.OrderedDict()
    for r in A[4:37]:
        if r[0]: 
            if r[4]: last[(r[0], r[1])] = (r[4], r[2])
        if not r[5] or not r[7]: continue
        ref, pos = last.get((r[0], r[1]), (r[4], r[2]))
        ph.setdefault(r[5], {'chr': r[6], 'bp': int(r[7]), 'gene': r[8], 'lit': []})['lit'].append(f'{r[0]} ({r[1]}:{pos or "position not given"}; {ref or "same locus"})')
    for m, v in ph.items():
        out.append(('PH', m, v['chr'], v['bp'] / 1e6, None, v['gene'], 'Table S7 A', 'Overlaps the previously reported locus/loci: ' + '; '.join(dict.fromkeys(v['lit'])) + '.'))
    for r in B[4:]:
        if r[10] == 'this study':
            pos = str(r[7]).strip(); s, e = (map(float, pos.split('-')) if '-' in pos else (float(pos), None))
            out.append((r[0], r[8], r[6], s, e, r[9], 'Table S7 B', f'Overlaps (within 1 Mb) the previously reported {r[3] or "locus"} at {r[2]} Mb on {r[1]} ({r[5].strip() if r[5] else "reference not given"}).'
                        + (f' Further literature markers listed there: {r[4]}.' if r[4] and r[4] != 'None' else '')))
    rep['mok_new'] = collections.Counter(o[0] for o in out)
    for tr, m, ch, s, e, gene, tab, lit in out:
        cls, trait, desc = TR[tr]; n = copy.deepcopy(base)
        n.update({'id': f'EXB-MK22-{sid(m)}-{tr}', 'name': m, 'marker': m, 'cls': 'MTA', 'disease': cls, 'chr': ch, 'ref': 'RefSeq v1.0', 'pve': '', 'stat': '', 'grade': 'C',
                  'curation': f'owner-supplied {tab} (Dec 2026); trait names from Methods 4.2 of the paper; replaces the earlier literature-marker extraction (23 Dec 2026)',
                  'trait': trait, 'trait_kind': 'named', 'evidence': f'trait as reported: {tr}; {desc}; marker listed in {tab} as significant in this study',
                  'note': f'MTA reported by Mokrzycka et al. (2022) for {trait}. Peak marker: {m} (DArTseq SNP). {POP}P-value and effect size are not given in {tab}. '
                          f'Position as reported: {ch}:{(str(round(s, 6)) + "-" + str(round(e, 6)) + " Mb") if e else (str(round(s, 6)) + " Mb")} (Chinese Spring RefSeq v1.0). '
                          + (f'Overlapping gene(s) and further markers as listed in the table: {gene}. ' if gene and gene != '-' else '') + lit + f' Source: {tab} of the supplementary file.'})
        put_v1(n, ch, round(s, 6), round(e, 6) if e else None)
        S.add(next(fn for fn in S.f if fn.endswith('/seed_ex21.json')), n)
    rep['mok_added'] = len(out)
    set_paper_note(S, 'PA_EX_10_3390_IJMS232315321', 'Replaced the earlier records (literature markers with a placeholder trait) by the paper\'s own DArTseq associations from Tables S7 A and S7 B: plant height (PH), kernels per spike (KN), kernel weight per spike (KW) and thousand kernel weight (TKW). Heading and flowering time (HT, FT) associations and the haplotype clusters (Table S4) need Table S3 of the paper.',
                   disease='Plant height', journal='International Journal of Molecular Sciences 23:15321')
    return {}
