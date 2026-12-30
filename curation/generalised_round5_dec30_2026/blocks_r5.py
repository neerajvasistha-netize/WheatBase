"""Round 5 (30 Dec 2026): table-block reader. For papers whose locus table prints the trait name once at the head of a block of rows (or in a column of the row itself),
this script reads the paper text (/home/claude/work/txt/<SOURCE>.txt) and gives each record the trait of the block in which its locus name is printed.
Nothing is guessed: a decision exists only if (1) the locus name is printed in a line of the table, and (2) a trait label named in r5_curated.BLOCKS stands in that line (mode 'row')
or in an earlier line of the same table and no other label has come after it (mode 'carry'). The lines themselves are written to blocks_audit_r5.csv.
Usage: python3 -I blocks_r5.py            (writes blocks_decisions_r5.csv, blocks_audit_r5.csv, blocks_unmatched_r5.csv)
"""
import sys, os, re, csv, json, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r5_curated as C
WEB = '/home/claude/wheatnhr-atlas/web/'
THREE = {'Other agronomic traits', 'Yield components (trait not stated)', 'Grain number (unit not stated)', 'Spike and grain traits (trait not stated)', 'Grain quality'}
THREE |= {'Agronomic / complex trait', 'Yield-related trait (specific trait not stated in the extraction)'}
EARLIER = ('trait specified from the source paper (26 Dec 2026)', 'trait specified from the source paper (29 Dec 2026)')
MARK = 'trait specified from the source paper (30 Dec 2026)'
CAP = re.compile(r'^\s*(Supplementary\s+)?(Table|TABLE|Tab\.|Fig\.|Figure|FIGURE)\s*S?\d+', re.I)
def tok(k): return re.compile(r'(?<![A-Za-z0-9_.-])' + re.escape(k) + r'(?![A-Za-z0-9_-])')

def load_records():
    out = collections.defaultdict(list)
    for f in sorted(glob.glob(WEB + 'seed_*.json')):
        for r in json.load(open(f, encoding='utf-8'))['reports']:
            if r.get('source') in C.BLOCKS and not r['id'].startswith('PA_') and 'disease' in r: out[r['source']].append(r)
    return out

def main():
    qrows = []
    for s_, qs in sorted(C.QUOTES.items()):
        if s_ not in C.BLOCKS: continue
        tx = re.sub(r'\s+', ' ', re.sub(r'[\x00-\x08\x0b-\x1f\xad]', '', open('/home/claude/work/txt/' + s_ + '.txt', errors='replace').read())).lower()
        for q in qs:
            qq = re.sub(r'\s+', ' ', q).strip().lower(); qrows.append((s_, q, 'exact' if qq in tx else 'NOT FOUND'))
    with open(HERE + '/quote_check_r5.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Source', 'Definition quoted', 'Result']); w.writerows(qrows)
    bad = [q for q in qrows if q[2] != 'exact']
    print('definitions quoted:', len(qrows), '| not found in the paper text:', len(bad))
    for q in bad: print('   NOT FOUND', q[0], q[1][:100])
    recs = load_records(); dis_rows = []; chrflag = []; dec = []; audit = []; unmatched = []; rep = collections.Counter()
    for s, specs in sorted(C.BLOCKS.items()):
        L = re.sub(r'[\x00-\x08\x0b-\x1f]', '', open('/home/claude/work/txt/' + s + '.txt', errors='replace').read()).split('\n')
        seen_ids = set(); by_id = {}
        for r in recs.get(s, []): by_id[r['id']] = r  # same id may sit in several seed files: the records are identical in name and class
        conflict = collections.defaultdict(list); disagree = collections.defaultdict(list)
        found = collections.defaultdict(list)  # rid -> [(class, label, how, lineno_label, lineno_marker, label_line, marker_line)]
        for sp in specs:
            redo = sp.get('redo', set())
            todo = {rid: r for rid, r in by_id.items() if (r['disease'] in THREE or r['disease'] in redo) and rid not in sp.get('skip', ())}
            todo = {rid: r for rid, r in todo.items() if r['disease'] in redo or not any(m in (r.get('curation') or '') for m in EARLIER + (MARK,))}
            toks = {rid: [tok(k.strip().strip('*')) for k in dict.fromkeys([r.get('name'), r.get('marker')]) if k and len(k.strip().strip('*')) >= 3 and not k.strip().endswith(('_', '-'))] for rid, r in todo.items()}
            if sp.get('pairs'):  # records named by one flanking marker, with 'A (A - B)' in the marker field: the table row prints the pair 'A-B' (or 'A/B')
                for rid, r in todo.items():
                    mm = re.search(r'\(\s*([^()\s]+)\s+-\s+([^()\s]+)\s*\)', r.get('marker') or '')
                    if mm: toks[rid].append(re.compile(r'(?<![A-Za-z0-9_.-])' + re.escape(mm.group(1)) + r'\s*[-/\u2013\u2014]\s*' + re.escape(mm.group(2)) + r'(?![A-Za-z0-9_-])'))
            byv = re.compile(sp['byvalue']) if sp.get('byvalue') else None
            if byv:  # records named only by a chromosome (or by the trait code): identified by the chromosome plus their explained-variance / LOD / effect value in the row; kept only if one trait results
                for rid, r in todo.items():
                    if byv.fullmatch((r.get('name') or '').strip()): toks[rid] = [tok(r['chr'].strip())]
            labs = [(re.compile(l[0]), l[1], l[2], re.compile(l[3]) if len(l) > 3 else None) for l in sp['labels']]  # optional 4th item: a pattern the table row itself must also show (e.g. the trait code inside the QTL name)
            pvecheck = sp.get('pvecheck', False)
            if sp.get('mode', 'carry') == 'carry' and not sp.get('end'): sys.exit('carry-mode block of ' + s + ' needs an end pattern (the text after a table must not inherit its last trait label)')
            startrx = re.compile(sp['start']); endrx = re.compile(sp['end']) if sp.get('end') else None
            colrx = re.compile(sp['colsplit']) if sp.get('colsplit') else None
            for a, line in enumerate(L):
                if not startrx.search(line): continue
                cur = {}; curline = {}; bounds = None
                for b in range(a, min(len(L), a + sp.get('maxlines', 300))):
                    t = L[b]
                    if b > a and (endrx.search(t) if endrx else (CAP.match(t) and not re.search(r'continued', t, re.I))): break
                    if colrx is not None and bounds is None:
                        ps = [m.start() for m in colrx.finditer(t)]
                        if len(ps) >= 2: bounds = [0] + ps[1:] + [len(t) + 400]
                    if colrx is not None and bounds is None: continue  # header of the columns not reached yet
                    pieces = [t] if colrx is None else [t[bounds[i]:bounds[i + 1]] for i in range(len(bounds) - 1)]
                    for pi, piece in enumerate(pieces):
                        hit = None
                        for rx, cl, wording, req in labs:
                            m = rx.search(piece)
                            if m and (hit is None or m.start() < hit[0]): hit = (m.start(), m.end(), cl, wording, req)
                        if hit:
                            cur[pi] = (hit[2], hit[3], hit[4]); curline[pi] = b
                            rest = piece[:hit[0]] + ' ' * (hit[1] - hit[0]) + piece[hit[1]:]
                        else: rest = piece
                        if sp.get('mode', 'carry') == 'row': use = (hit and (hit[2], hit[3], hit[4]), b if hit else None)
                        else: use = (cur.get(pi), curline.get(pi))
                        if not use[0]: continue
                        for rid, ks in toks.items():
                            ch = (todo[rid].get('chr') or '').strip(); chok = (not ch) or (not sp.get('chrcheck', True)) or re.search(r'(?<![A-Za-z0-9])' + re.escape(ch) + r'(?![A-Za-z0-9])', rest)
                            if (not chok) and any(k.search(rest) for k in ks): conflict[rid].append((use[0][1], b + 1, re.sub(r'\s+', ' ', rest).strip()[:140]))
                            if chok and any(k.search(rest) for k in ks):
                                if pvecheck:  # the same marker stands in several rows: the row must print this record's explained variance
                                    try: pv = float(todo[rid].get('pve'))
                                    except (TypeError, ValueError): pv = None
                                    if pv is not None and not any(abs(float(x) - pv) < 1e-9 for x in re.findall(r'(?<![\d.])\d+\.?\d*(?![\d.])', rest)): continue
                                if use[0][2] is not None and not use[0][2].search(rest):
                                    disagree[rid].append((use[0][1], b + 1, re.sub(r'\s+', ' ', rest).strip()[:140])); continue
                                found[rid].append((use[0][0], use[0][1], sp.get('how', 'trait named in the table block'), use[1] + 1, b + 1, re.sub(r'\s+', ' ', L[use[1]]).strip()[:140], re.sub(r'\s+', ' ', t).strip()[:140]))
        for sp in specs:  # a by-value record must give exactly one trait
            if sp.get('byvalue'):
                bv = re.compile(sp['byvalue'])
                for rid, r in by_id.items():
                    if rid in found and bv.fullmatch((r.get('name') or '').strip()) and len({x[0] for x in found[rid]}) > 1: del found[rid]
        for rid, r in by_id.items():
            if rid not in found: continue
            seen = collections.OrderedDict()
            for cl, wording, how, ll, ml, lt, mt in found[rid]:
                if (cl, wording) not in seen: seen[(cl, wording)] = (how, ll, ml, lt, mt)
            for (cl, wording), (how, ll, ml, lt, mt) in seen.items():
                dec.append((rid, s, r.get('name'), r['disease'], cl, wording, how)); audit.append((rid, s, r.get('name'), wording, ll, lt, ml, mt)); rep['decisions'] += 1
        for rid, cf in conflict.items():
            if rid not in found:
                r = by_id[rid]; w, ln, tx = cf[0]
                chrflag.append((rid, s, r.get('name'), r.get('chr'), w, ln, tx))
        for rid, cf in disagree.items():
            if rid not in found:
                r = by_id[rid]; w, ln, tx = cf[0]
                dis_rows.append((rid, s, r.get('name'), r.get('pve'), w, ln, tx))
        for rid, r in by_id.items():
            if (r['disease'] in THREE) and rid not in found and not any(m in (r.get('curation') or '') for m in EARLIER + (MARK,)): unmatched.append((rid, s, r.get('name'), r['disease']))
        rep['sources'] += 1
    with open(HERE + '/blocks_decisions_r5.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Class before', 'Atlas class', 'Trait as printed', 'How read']); w.writerows(dec)
    with open(HERE + '/blocks_audit_r5.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Trait as printed', 'Line of the trait label', 'Text of that line', 'Line of the locus', 'Text of that line']); w.writerows(audit)
    with open(HERE + '/blocks_unmatched_r5.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Class']); w.writerows(unmatched)
    with open(HERE + '/blocks_chr_conflict_r5.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Chromosome in the atlas', 'Trait printed with the locus', 'Line', 'Table row (chromosome differs)']); w.writerows(chrflag)
    with open(HERE + '/blocks_label_disagree_r5.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'pve', 'Heading of the block', 'Line', 'Table row (its own trait code differs from the heading)']); w.writerows(dis_rows)
    print('records whose row code disagrees with the block heading (left unchanged):', len(dis_rows))
    print('records whose table row names another chromosome (left unchanged):', len(chrflag))
    print(dict(rep), '| records of the block sources not read:', len(unmatched), '| records read for several traits:', sum(1 for k, v in collections.Counter(d[0] for d in dec).items() if v > 1))
    # every class named in a decision must have a section (existing atlas class or NEWC)
    sys.path.insert(0, HERE + '/../trait_specific_dec24_2026'); import atlas_dis as D
    exist = {n for n, c, s in D.DIS}
    miss = sorted({d[4] for d in dec if d[4] not in exist and d[4] not in C.NEWC})
    print('classes without a section:', miss)
if __name__ == '__main__': main()
