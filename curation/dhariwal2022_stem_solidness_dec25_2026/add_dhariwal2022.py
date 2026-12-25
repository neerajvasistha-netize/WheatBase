"""Dhariwal, Hiebert and Randhawa (2022) Front. Plant Sci. 13:1035620, doi 10.3389/fpls.2022.1035620 (source SX_036).
Run from the repository root:  python3 -I curation/dhariwal2022_stem_solidness_dec25_2026/add_dhariwal2022.py [--dry]

1. Adds the 23 QTL of Table 1 (21 distinct QTL names; 'Sadash/P2711' 10, 'AAC Innova/P2711' 13) as new records in web/seed_nw01.json.
   Position: RefSeq v2.1 base-pair position of the closest SNP given in the table (as reported, grade A); RefSeq v1.0 and the 13 cultivar
   assemblies by the gene-anchor lift-over (curation/pangenome_anchors_dec2026/relift.py).
2. Corrects the 128 records of the same source that came from supplementary Table S6 (web/seed_sx02.json). Their positions are
   linkage-map positions in cM (they equal the cM column of Table 1) but had been stored as RefSeq v2.1 Mb. The physical position is
   removed (chromosome only, grade D) and the cM value is kept in the note. 14 of them carried 'Other agronomic traits'; the paper
   names all of them stem solidness, so they are set to 'Stem solidness'.
3. Updates the paper entry PA_SX_036 and lists seed_nw01.json in web/index.html.
"""
import json, re, os, sys, csv, copy, collections
DRY = '--dry' in sys.argv
ROOT = os.getcwd(); W = ROOT + '/web/'; HERE = ROOT + '/curation/dhariwal2022_stem_solidness_dec25_2026/'
sys.path.insert(0, ROOT + '/curation/pangenome_anchors_dec2026'); import relift as RL
LEN = json.load(open(ROOT + '/curation/position_range_fix_dec24_2026/chr_lengths.json'))['refseq_v2.1_extent']
SRC = 'SX_036'; CIT = 'Dhariwal et al. (2022)'
SAD, INN = "'Sadash/P2711'", "'AAC Innova/P2711'"
# population, group, QTL, chr (linkage group), pos cM, CI lo, CI hi, LODmax, add. effect max, %R2 S, %R2 Int., environments, S and/or Int., SNP, SNP cM, SNP bp (RefSeq v2.1), donor allele, common to both populations
T = [
 (SAD,'major and stable','QSst.lrdc-3B','3B',183.9,167.1,184.7,53.8,-1.33,64.0,77.0,'LTFD14, LTFD19, LTGH19, C','S, I1 – I4','IWB11701',184.1,843247610,'P2711',1),
 (SAD,'major and stable','QSst.lrdc-3D','3D',20.4,18.7,21.5,35.6,-1.56,40.0,52.0,'LTFD14, LTFD19, LTGH19, C','S, I1 – I4','TG3069',20.4,603821560,'P2711',1),
 (SAD,'minor','QSst.lrdc-1D','1D.1',5.3,1.2,10.1,3.4,-0.24,5.0,5.0,'LTGH19','S, I3','IWA3753',7.8,3051756,'P2711',0),
 (SAD,'minor','QSst.lrdc-2A','2A',53.9,42.2,69.7,10.4,-0.43,6.0,11.0,'LTFD14, LTFD19, C','S, I1 – I3','IWB11289',53.9,64102080,'P2711',1),
 (SAD,'minor','QSst.lrdc-4A.1','4A',3.4,0.0,15.1,6.2,-0.32,4.0,6.0,'LTFD14','S, I2','IWB8008',0.0,3365864,'P2711',0),
 (SAD,'minor','QSst.lrdc-4A.2','4A',50.0,43.1,52.8,3.7,-0.15,3.0,2.0,'C','S, I2','IWB46934',50.0,487314533,'P2711',1),
 (SAD,'minor','QSst.lrdc-5A.1','5A',75.7,73.0,91.8,4.0,-0.25,2.0,6.0,'LTGH19, C','S, I2','IWB36264',76.4,485652482,'P2711',1),
 (SAD,'minor','QSst.lrdc-5A.2','5A',166.9,140.5,172.7,6.1,0.32,9.0,9.0,'LTGH19, C','S, I2 – I4','IWB47006',166.8,609465091,'HP',0),
 (SAD,'minor','QSst.lrdc-6B','6B',93.8,65.0,108.2,4.6,0.28,3.0,8.0,'LTFD14, LTGH19','S, I1, I3','IWB60190',92.7,657946476,'HP',0),
 (SAD,'minor','QSst.lrdc-7B','7B',8.1,4.9,14.3,3.2,0.15,2.0,None,'C','S','IWB6919',11.9,3541540,'HP',0),
 (INN,'major and stable','QSst.lrdc-3B','3B',168.8,157.0,170.6,75.0,-1.18,52.0,58.0,'NZFD13, LTGH15, LTFD15, LTFD19, C','S, I1 – I4','IWA1756',168.7,843250756,'P2711',1),
 (INN,'major and stable','QSst.lrdc-3D','3D',16.5,12.2,16.5,88.0,-1.00,46.0,56.0,'NZFD13, LTGH15, LTFD15, LTFD19, C','S, I1 – I4','IWB52401',16.5,611013692,'P2711',1),
 (INN,'minor','QSst.lrdc-1B','1B',33.2,32.9,33.9,3.5,-0.12,1.0,None,'LTGH15','S','IWB26730',33.2,10355943,'P2711',0),
 (INN,'minor','QSst.lrdc-2A.1','2A',16.1,14.8,16.2,3.2,-0.16,2.0,None,'LTFD19','S','IWB10662',16.0,36651065,'P2711',0),
 (INN,'minor','QSst.lrdc-2A.2','2A',58.7,46.3,60.2,7.5,-0.21,3.0,3.0,'LTGH15, C','S, I1 – I4','IWA3194',58.6,76368584,'P2711',1),
 (INN,'minor','QSst.lrdc-2B','2B',56.3,47.9,81.4,3.7,0.97,None,4.0,'LTGH15, LTFD15, LTFD19','I2 – I3','IWA5410',56.1,52005347,'HP',0),
 (INN,'minor','QSst.lrdc-2D','2D',141.1,135.9,142.7,3.6,-0.52,None,5.0,'LTFD15','I1','IWB64223',141.0,640832761,'P2711',0),
 (INN,'minor','QSst.lrdc-4A','4A',24.3,21.6,34.8,4.2,-0.17,None,3.0,'LTGH15','I1','IWB1356',24.6,345813273,'P2711',1),
 (INN,'minor','QSst.lrdc-4D','4D',16.9,13.7,28.3,3.8,-0.24,4.0,6.0,'LTFD15','S, I1','IWB12286',16.8,455964578,'P2711',0),
 (INN,'minor','QSst.lrdc-5A','5A',67.0,53.1,72.8,4.0,-0.16,1.0,2.0,'LTGH15','S, I2 – I3','IWB71951',67.0,482845859,'P2711',1),
 (INN,'minor','QSst.lrdc-5B','5B',55.5,52.3,57.5,6.4,-0.24,2.0,2.0,'LTGH15','S, I2 – I4','IWB72268',55.4,459560328,'P2711',0),
 (INN,'minor','QSst.lrdc-5D','5D',60.9,37.1,74.3,5.3,0.20,2.0,4.0,'LTGH15','S, I1, I3','IWB63558',60.8,465885796,'HP',0),
 (INN,'minor','QSst.lrdc-7B','7B',14.0,8.6,19.2,4.3,-0.17,None,2.0,'LTGH15','I3','IWB51995',9.0,13398372,'P2711',0),
]
HOLLOW = {SAD: 'Sadash', INN: 'AAC Innova'}
ENVS = {'NZFD13':'New Zealand field trial 2013','LTFD14':'Lethbridge field trial 2014','LTGH15':'Lethbridge greenhouse 2015','LTFD15':'Lethbridge field trial 2015',
        'LTGH19':'Lethbridge greenhouse 2019','LTFD19':'Lethbridge field trial 2019','C':'pooled (combined) data'}
TRAIT_STEM = 'Stem solidness'
def scope_text(s):
    "'S, I1 – I4' -> 'whole-stem solidness score (S) and internode solidness scores I1 – I4'"
    parts = [p.strip() for p in s.split(',')]; stem = 'S' in parts; ints = [p for p in parts if p != 'S']
    bits = (['whole-stem solidness score (S)'] if stem else []) + (['internode solidness score%s %s' % ('s' if len(ints) > 1 or '–' in ints[0] else '', ', '.join(ints))] if ints else [])
    return ' and '.join(bits)
def fmt(x): return 'na' if x is None else ('%g' % x)

# ------------------------------------------------------------------ 1. new records from Table 1
d_sx = json.load(open(W + 'seed_sx02.json', encoding='utf-8'))
old = [r for r in d_sx['reports'] if r.get('source') == SRC]
tmpl = next(r for r in old if r['name'] == 'QSst.lrdc-3B')
sites = {s.get('locality'): s for s in tmpl['locx']['sites']}
leth, linc = sites['Lethbridge'], sites['Lincoln']
def locx_for(pop, envs):
    L = copy.deepcopy(leth); L['env'] = '; '.join(e for e in re.split(r',\s*', envs) if e.startswith('LT'))
    yrs = sorted({'20' + e[-2:] for e in L['env'].split('; ') if e}); L['years'] = ', '.join(yrs)
    L['trial'] = 'field and greenhouse' if 'GH' in L['env'] and 'FD' in L['env'] else ('greenhouse' if 'GH' in L['env'] else 'field')
    ss = [L] if L['env'] else []
    if pop == INN and 'NZFD13' in envs:
        N = copy.deepcopy(linc); N['env'] = 'NZFD13'; N['years'] = '2013'; ss.append(N)
    x = copy.deepcopy(tmpl['locx']); x['sites'] = ss; x['n'] = len(ss); x['batch'] = 'loc-2026-12-25a'
    if len(ss) == 1: x['aff'] = 'Canada'
    return x
new = []
for i, (pop, grp, q, lg, pos, lo, hi, lod, add, r2s, r2i, envs, scope, snp, snpcm, bp, donor, common) in enumerate(T, 1):
    ch = re.match(r'[1-7][ABD]', lg).group(0); mb = round(bp / 1e6, 6)
    ext = LEN.get(ch); assert ext and mb <= ext + 0.005, (q, ch, mb, ext)
    don = donor if donor == 'P2711' else HOLLOW[pop]
    r2 = [v for v in (r2s, r2i) if v is not None]
    r = {'id': 'DX-DHAR22-%02d' % i, 'name': q, 'cls': 'QTL', 'disease': TRAIT_STEM, 'chr': ch, 'start': None, 'end': None, 'peak': mb, 'ref': 'RefSeq v2.1',
         'marker': snp, 'pve': '%g' % max(r2), 'stat': 'LOD %g' % lod, 'source': SRC, 'grade': 'A',
         'curation': "Table 1 of the paper, read from the PDF supplied by the owner (25 Dec 2026); position as reported on RefSeq v2.1",
         'evidence': 'trait as reported: stem solidness (S) and/or internode solidness (I1 – I4) scores; Table 1',
         'note': ("QTL for stem solidness reported by %s, Table 1, %s population, %s QTL. Linkage-map position at the highest LOD %g cM (QTL interval %g – %g cM%s). "
                  "Closest marker %s at %g cM, %s bp (IWGSC RefSeq v2.1, as reported). LODmax %g; additive effectmax %g; %%R2max %s (S, whole stem) and %s (Int., internodes). "
                  "Detected for %s in %s. Donor allele %s%s.%s Source: Table 1.") % (
                  CIT, pop, grp, pos, lo, hi, '; linkage group %s' % lg if lg != ch else '', snp, snpcm, format(bp, ','), lod, add, fmt(r2s), fmt(r2i),
                  scope_text(scope), envs.replace(', C', ', pooled data (C)') if envs == 'C' or envs.endswith(', C') else envs,
                  'P2711, the solid-stem parent' if donor == 'P2711' else '%s, the hollow-stem parent (HP)' % HOLLOW[pop], '',
                  ' QTL common to both populations (marked in the table).' if common else ''),
         'country': 'Canada' if pop == SAD else 'New Zealand; Canada', 'locx': locx_for(pop, envs), 'species': 'Triticum aestivum (bread wheat)',
         'effect': 'additive effectmax %g (solidness-increasing allele from %s)' % (add, 'P2711' if donor == 'P2711' else HOLLOW[pop]), 'donor': don,
         'trait': '%s: %s' % (TRAIT_STEM, scope_text(scope)), 'trait_kind': 'named',
         'asm': {'RefSeq v2.1': {'chr': ch, 'flag': 'as_reported', 'peak': mb}}}
    r['note'] = r['note'].replace('Donor allele P2711, the solid-stem parent.', 'Donor allele P2711, the solid-stem parent.')
    RL.fix(r)
    new.append(r)
print('new records', len(new), '| cultivar flags', collections.Counter(v.get('flag') for r in new for k, v in r['asm'].items() if k not in ('RefSeq v1.0', 'RefSeq v2.1')))

# ------------------------------------------------------------------ 2. correct the 128 supplementary S6 records
ci = collections.defaultdict(list)
for (pop, grp, q, lg, pos, lo, hi, *_r) in T: ci[q].append((pop, lo, hi))
rows = []; n_tr = 0
for r in old:
    m = re.search(r'Position as reported: ([0-9.]+) \(IWGSC RefSeq v2\.1\)\.', r['note']); assert m, r['id']
    cm = float(m.group(1)); inside = [p for (p, lo, hi) in ci.get(r['name'], []) if lo - 0.05 <= cm <= hi + 0.05]
    rows.append([r['id'], r['name'], r['chr'], cm, r.get('peak'), ' / '.join('%s %g – %g cM' % (p, lo, hi) for p, lo, hi in ci.get(r['name'], [])),
                 'inside' if inside else ('QTL name not in Table 1' if r['name'] not in ci else 'outside')])
    if r['disease'] == 'Other agronomic traits':
        r['_disease_was'] = r['disease']; r['disease'] = TRAIT_STEM; r['trait_kind'] = 'named'
        r['trait'] = next(x['trait'] for x in old if x.get('trait'))   # the same description the other 114 carry
        r['curation'] += ' | trait specified from the source paper (25 Dec 2026): all QSst.lrdc loci are stem solidness QTL'; n_tr += 1
    r['note'] = r['note'].replace(m.group(0), ('Position as reported: %s cM on the population linkage map (the supplementary table gives genetic positions; an earlier import stored the value as RefSeq v2.1 Mb and '
        'placed it wrongly; corrected 25 Dec 2026). No physical position for this environment-specific peak: the physical position of the QTL is in the Table 1 records of the same QTL name.') % m.group(1))
    r['peak'] = None; r['start'] = None; r['end'] = None; r['asm'] = {}; r['ref'] = 'RefSeq v1.0'; r['grade'] = 'D'
    r['curation'] += ' | position corrected: cM had been stored as Mb (25 Dec 2026)'
print('S6 records corrected', len(old), '| trait set', n_tr, '|', collections.Counter(x[-1] for x in rows))
with open(HERE + 'sx036_position_correction.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Record id', 'QTL', 'Chr', 'Position in supplementary Table S6', 'Value stored before as RefSeq v2.1 Mb', 'Table 1 interval of the same QTL (cM)', 'S6 value inside the Table 1 cM interval?']); w.writerows(rows)
with open(HERE + 'dhariwal2022_table1_records.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Record id', 'Population', 'Group', 'QTL', 'Chr', 'Peak position cM', 'CI cM', 'LODmax', 'Additive effectmax', '%R2 S', '%R2 Int.', 'Environments', 'S and/or Int.', 'Closest SNP', 'SNP cM', 'SNP bp (RefSeq v2.1)', 'Donor allele', 'Peak Mb v2.1', 'Peak Mb v1.0', 'Cultivar assemblies placed'])
    for r, t in zip(new, T):
        a = r['asm']; w.writerow([r['id'], t[0], t[1], t[2], r['chr'], t[4], '%g – %g' % (t[5], t[6]), t[7], t[8], fmt(t[9]), fmt(t[10]), t[11], t[12], t[13], t[14], t[15], t[16], r['peak'],
                                  (a.get('RefSeq v1.0') or {}).get('peak'), sum(1 for k, v in a.items() if k not in ('RefSeq v1.0', 'RefSeq v2.1') and v.get('flag') in ('ok', 'inverted'))])

# ------------------------------------------------------------------ 3. paper entry, class check, seed list
d_ab = json.load(open(W + 'seed_ab01.json', encoding='utf-8'))
pa = next(r for r in d_ab['reports'] if r['id'] == 'PA_SX_036')
pa['disease'] = TRAIT_STEM; pa['where'] = 'Table 1; supplementary files'
pa['notes'] = ("151 records: 23 QTL of Table 1 (owner's PDF, 25 Dec 2026, positions as reported on RefSeq v2.1) and 128 from the owner's threshold-filtered supplementary-file extraction "
               "(10 Dec 2026; their cM positions had been stored as Mb and were corrected on 25 Dec 2026); citation from the paper's first page (owner's check); DOI resolves")
idx = open(W + 'index.html', encoding='utf-8').read()
m = re.search(r'const DIS=(\[.*?\]);\n', idx, re.S); assert any(e[0] == TRAIT_STEM for e in json.loads(m.group(1)))
if '"seed_nw01.json"' not in idx: idx = idx.replace('"seed_fix01.json","seed_ad64.json"', '"seed_fix01.json","seed_nw01.json","seed_ad64.json"', 1); assert '"seed_nw01.json"' in idx
if DRY: print('dry run: nothing written'); sys.exit()
if os.path.exists(W + 'seed_nw01.json'): sys.exit('already applied (web/seed_nw01.json exists); restore the seed files with git before running again')
open(W + 'seed_nw01.json', 'w', encoding='utf-8').write(json.dumps({'reports': new, 'sources': {}}, ensure_ascii=False, separators=(',', ':')))
open(W + 'seed_sx02.json', 'w', encoding='utf-8').write(json.dumps(d_sx, ensure_ascii=False))
open(W + 'seed_ab01.json', 'w', encoding='utf-8').write(json.dumps(d_ab, ensure_ascii=False))
open(W + 'index.html', 'w', encoding='utf-8').write(idx)
print('written')
