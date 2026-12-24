"""Final review files, built from the seed files as they stand after fix_traits.py / fix_pa.py:
trait_to_class_map.csv, left_unchanged.csv, source_status.csv, download_list.csv, WheatBase_trait_download_list.xlsx, numbers.json"""
import sys, os, re, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
_sp = importlib.util.spec_from_file_location('pubslib', HERE + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds, WEB = _pl.Seeds, _pl.WEB
import atlas_dis as D
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
THREE = ['Grain quality', 'Spike and grain traits (trait not stated)', 'Glaucousness and cuticular wax']
MARK = 'trait specified from the source paper (24 Dec 2026)'
SEC = {n: s for n, c, s in D.DIS}
rows = {r['source']: r for r in csv.DictReader(open(HERE + '/sources_in_scope.csv', encoding='utf-8'))}
S = Seeds()
recs = {}
for s in rows:
    for fn, r in S.src(s):
        if r['id'].startswith('PA_') or 'disease' not in r: continue
        recs[r['id']] = r   # one entry per id (copies carry the same change)
done = {i: r for i, r in recs.items() if MARK in (r.get('curation') or '')}
left = {i: r for i, r in recs.items() if r['disease'] in THREE}
# the original record count per source = records now in the source (the split records are new ids)
split_new = {i for i in done if re.search(r'-t\d+$', i) and 'The paper lists this locus for' in (done[i].get('note') or '')}
mp = collections.Counter()
for i, r in done.items():
    note = r.get('note') or ''; seg = note.split('Trait specified 24 Dec 2026 from the source paper: ', 1)[-1]
    seg = re.split(r'\. (?:Earlier trait field|The paper lists)', seg)[0].rstrip('. ')
    how = seg.rsplit(' (', 1)[-1].rstrip(')') if ' (' in seg else ''
    mp[(r.get('trait'), r['disease'], how)] += 1
with open(HERE + '/trait_to_class_map.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Trait as read from the paper', 'Atlas class', 'Section', 'How read', 'Records'])
    for (t, c, h), n in sorted(mp.items(), key=lambda x: (x[0][1], str(x[0][0]))): w.writerow([t, c, SEC.get(c, ''), h, n])
why = {r['Atlas id']: r['Why not specified'] for r in list(csv.DictReader(open(HERE + '/left_unchanged_run1.csv', encoding='utf-8')))}
with open(HERE + '/left_unchanged.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Atlas class (unchanged)', 'Why not specified'])
    for i, r in sorted(left.items(), key=lambda x: (x[1]['source'], x[0])): w.writerow([i, r.get('name'), r['source'], r['disease'], why.get(i, 'no trait found in paper text')])
kf = {a: (b, c) for a, b, c in pickle.load(open('/home/claude/work/keyfound.pkl', 'rb'))} if (pickle := __import__('pickle')) else {}
per = collections.defaultdict(lambda: collections.Counter())
for i, r in recs.items():
    s = r['source']; per[s]['total'] += 1
    if i in done: per[s]['done'] += 1
    if i in left: per[s]['left'] += 1; per[s][r['disease']] += 1
REMARK = {
 'EX_10_1371_JOURNAL': 'The atlas holds only a partial DOI for this source (10.1371/journal), so the paper itself could not be identified: please tell me which PLOS ONE paper it is, or send the PDF.',
 'DX_WB_B22_1047': 'The 80 loci are the candidate-gene SNPs of Table 2 (allele frequencies only). Only those significant in Table 4 can be assigned to yellow index or yellow pigment content.',
 'EX_10_3389_FPLS_2016_01032': 'The 71 marker names are not in the paper text; they are in the supplementary QTL table.',
 'SX_043': 'The trait for each locus is a DUS characteristic listed in Supplementary Table 5.',
 'EX_10_3389_FPLS_2020_611605': 'These are gene records; the paper does not state one trait per gene (GlutoPeak traits are reported together).',
 'EX_10_1186_1471_2164_15_873': 'Maccaferri 2014 consensus map: needs the paper and its supplementary QTL table.'}
have_txt = lambda s: os.path.exists(f'/home/claude/work/txt/{s}.txt')
status = []; dl = []
for s in sorted(rows, key=lambda s: -per[s]['left']):
    p = per[s]; m = rows[s]
    st_ = 'all specified' if p['left'] == 0 else ('partly specified' if p['done'] else 'none specified')
    status.append([s, m['citation'], m['doi'], p['total'], p['done'], p['left'], st_, 'yes' if have_txt(s) else 'no'])
    if p['left'] == 0: continue
    nk, kfound = (kf.get(s) or (None, None))
    if not have_txt(s): reason = 'No paper or supplement file for this source was found on your Mac'; todo = 'The paper (PDF) and its supplementary tables'
    elif kfound is not None and nk and kfound / max(nk, 1) < 0.25: reason = 'The file on your Mac does not list these loci by marker or QTL name'; todo = 'The supplementary table that lists each marker or QTL with its trait'
    else: reason = 'The loci are in the file on your Mac, but the trait is not given beside them (or is given in a form not yet mapped)'; todo = 'The supplementary table with the trait for each QTL or marker, or tell me which trait the loci belong to'
    link = m['url'] or (('https://doi.org/' + m['doi']) if m['doi'] else '')
    dl.append([s, m['citation'], link, p['left'], p['Grain quality'], p['Spike and grain traits (trait not stated)'], p['total'], 'yes' if have_txt(s) else 'no', reason, todo, REMARK.get(s, '')])
with open(HERE + '/source_status.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Source', 'Citation', 'DOI', 'Locus records', 'Specified', 'Still generic', 'Status', 'Paper file found on Mac']); w.writerows(status)
hdr = ['Source ID', 'Paper', 'Link', 'Loci still generic', 'of which Grain quality', 'of which Spike and grain traits (trait not stated)', 'Loci of the paper in the atlas', 'Paper file found on your Mac', 'Why the trait is missing', 'What to download', 'Note']
with open(HERE + '/download_list.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(dl)
num = {'locus records that were in the three classes': len(done) - len(split_new) + len(left), 'specified': len(done), 'still generic': len(left), 'new split records this task': len(split_new),
       'classes of specified': len({r['disease'] for r in done.values()}), 'sources with loci still generic': len(dl),
       'still generic by class': {c: sum(1 for r in left.values() if r['disease'] == c) for c in THREE},
       'sources without a paper file': sum(1 for d in dl if d[7] == 'no'), 'loci in sources without a paper file': sum(d[3] for d in dl if d[7] == 'no'),
       'sources needing the supplementary marker table': sum(1 for d in dl if d[8].startswith('The file on your Mac does not')), 'loci there': sum(d[3] for d in dl if d[8].startswith('The file on your Mac does not')),
       'sources with loci but no trait beside them': sum(1 for d in dl if d[8].startswith('The loci are in')), 'loci there2': sum(d[3] for d in dl if d[8].startswith('The loci are in'))}
json.dump(num, open(HERE + '/numbers.json', 'w'), indent=1); print(json.dumps(num, indent=1))

# records of one paper that now share locus, class, PVE and p-value (kept, listed for review)
by = collections.defaultdict(dict)
for i, r in recs.items(): by[(r['source'], r.get('name'), r['disease'], str(r.get('pve')), str(r.get('stat')))][i] = r
dupg = [(k, v) for k, v in by.items() if len(v) > 1 and any(MARK in (r.get('curation') or '') for r in v.values())]
with open(HERE + '/possible_duplicates_kept.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Source', 'Locus', 'Class', 'PVE', 'p-value', 'Atlas ids sharing them', 'Trait wording(s)'])
    for k, v in sorted(dupg): w.writerow([k[0], k[1], k[2], k[3], k[4], ' '.join(sorted(v)), ' | '.join(sorted({r.get('trait') or '' for r in v.values()}))])
print('possible duplicate groups kept:', len(dupg))
# paper-list entries whose class was set
with open(HERE + '/paper_entries_set.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Paper entry', 'Class now', 'Class before', 'Notes'])
    n_pa = 0
    for pid in sorted(k for k in S.idx if k.startswith('PA_')):
        for fn, pr in S.idx[pid][:1]:
            if 'Trait specified 24 Dec 2026 from the paper' in (pr.get('notes') or ''): w.writerow([pid, pr['disease'], pr.get('_disease_was'), pr.get('notes')]); n_pa += 1
print('paper entries set:', n_pa)
# workbook
F = 'Arial'; wb = Workbook(); ws = wb.active; ws.title = 'Summary'
def table(ws, header, data, widths):
    ws.append(header)
    for c in ws[1]: c.font = Font(name=F, bold=True, color='FFFFFF', size=10); c.fill = PatternFill('solid', fgColor='2F5D50'); c.alignment = Alignment(wrap_text=True, vertical='top')
    for r_ in data: ws.append(r_)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font = Font(name=F, size=10); c.alignment = Alignment(wrap_text=True, vertical='top')
    for i, wd in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = wd
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
lines = [['WheatBase: specific traits for the three generic classes (24 Dec 2026)', ''], ['', ''],
 ['Locus records that were in Grain quality, Spike and grain traits (trait not stated) or Glaucousness and cuticular wax', num['locus records that were in the three classes']],
 ['Now carry one specific trait read from the paper (including the new records below)', len(done)], ['  of which new records made because the paper lists the locus for several traits', len(split_new)],
 ['Still generic (the paper files on your Mac do not give the trait)', len(left)], ['  Grain quality', num['still generic by class']['Grain quality']],
 ['  Spike and grain traits (trait not stated)', num['still generic by class']['Spike and grain traits (trait not stated)']], ['  Glaucousness and cuticular wax', num['still generic by class']['Glaucousness and cuticular wax']],
 ['', ''], ['Papers to download (sheet "Papers to download")', len(dl)],
 ['  with no paper file found on your Mac: loci', num['loci in sources without a paper file']], ['  paper on your Mac without the marker or QTL list: loci', num['loci there']], ['  paper on your Mac with loci but no trait beside them: loci', num['loci there2']]]
for l in lines: ws.append(l)
ws['A1'].font = Font(name=F, bold=True, size=12)
for row in ws.iter_rows(min_row=2):
    for c in row: c.font = Font(name=F, size=10)
ws.column_dimensions['A'].width = 100; ws.column_dimensions['B'].width = 12
w2 = wb.create_sheet('Papers to download'); table(w2, hdr, dl, [26, 60, 38, 10, 12, 16, 12, 12, 48, 48, 60])
w3 = wb.create_sheet('Loci still generic'); table(w3, ['Atlas id', 'Locus', 'Source', 'Class (unchanged)', 'Why'], [[i, r.get('name'), r['source'], r['disease'], why.get(i, 'no trait found in paper text')] for i, r in sorted(left.items(), key=lambda x: (x[1]['source'], x[0]))], [16, 28, 34, 36, 48])
w4 = wb.create_sheet('Trait map'); table(w4, ['Trait as read from the paper', 'Atlas class', 'Section', 'How read', 'Records'], [[t, c, SEC.get(c, ''), h, n] for (t, c, h), n in sorted(mp.items(), key=lambda x: (x[0][1], str(x[0][0])))], [44, 40, 16, 20, 10])
wb.save(HERE + '/WheatBase_trait_download_list.xlsx'); print('workbook saved')
