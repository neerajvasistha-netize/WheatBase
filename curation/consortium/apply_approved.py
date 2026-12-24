"""Apply the submissions that the curator approved on the Claude page to the website.

The Claude page writes one small document per approved change into the database collection "approved"
(kind new | edit | flag). This script turns those documents into web/fast/community.json, which index.html reads at
start-up and lays over the records, so the website shows the change without rebuilding the fast bundles.
It also converts every new or moved position (RefSeq v1.0, RefSeq v2.1 and the 13 cultivar assemblies).

    python3 -I curation/consortium/apply_approved.py approved.json [--web web] [--citations citations.json] [--dry]

approved.json  the dump of the "approved" collection (a list of documents, or {docs:[...]}, or {id: data}).
               Documents with applied == true are skipped; the others are applied in time order. Running the script
               twice on the same dump gives the same file (idempotent).
--citations    optional {doi: "Authors (year) Title. Journal vol: pages"} to replace placeholder citations
               ("doi:10.xxxx/...") written when a member gave only a DOI. Check each one in Crossref first.
--dry          report what would change and write nothing.

Writes:  <web>/fast/community.json            the overlay (edits by id, new records, new sources, paper entries)
         <web>/../curation/consortium/last_run/asm_writeback.json   converted positions to copy back into the
                                               database reports/<id> documents, and the approved/<doc> ids to mark applied
Nothing in the output carries an e-mail address: contributors appear only by name and institution, as approved."""
import sys, os, json, re, time, copy, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pangenome_anchors_dec2026'))
import relift                      # loads liftover_atlas, the gene anchors of all 13 cultivars and chr lengths
L = relift.L

args = [a for a in sys.argv[1:] if not a.startswith('--')]
def opt(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name); return sys.argv[i + 1] if i + 1 < len(sys.argv) else default
    return default
DRY = '--dry' in sys.argv
WEB = os.path.abspath(opt('--web', os.path.join(HERE, '..', '..', 'web')))
if len(args) < 1: sys.exit(__doc__)
CHRRE = re.compile(r'^[1-7][ABD]$')

def docs_of(x):
    if isinstance(x, dict) and 'docs' in x: x = x['docs']
    if isinstance(x, dict) and all(isinstance(v, dict) for v in x.values()) and 'kind' not in x:
        x = [{**v, '_id': k} for k, v in x.items()]
    out = []
    for d in x:
        if isinstance(d, dict) and 'data' in d and isinstance(d['data'], dict): d = {**d['data'], '_id': d.get('id') or d.get('_id') or d.get('path')}
        out.append(d)
    return out

APP = [d for d in docs_of(json.load(open(args[0]))) if isinstance(d, dict) and d.get('kind') in ('new', 'edit', 'flag') and not d.get('applied')]
APP.sort(key=lambda d: (d.get('at') or '', str(d.get('_id'))))
CIT = json.load(open(opt('--citations'))) if opt('--citations') else {}
P = os.path.join(WEB, 'fast', 'community.json')
C = json.load(open(P)) if os.path.exists(P) else {}
C.setdefault('edits', {}); C.setdefault('new', []); C.setdefault('sources', {})
NEWIX = {r['id']: i for i, r in enumerate(C['new'])}
report, writeback, applied = [], {}, []

def fnum(v):
    try: return None if v in (None, '') else float(v)
    except Exception: return None

def place(rec):
    """Compute rec['asm'] from rec's chr, ref, start, end, peak. Returns a note string."""
    ch, ref = rec.get('chr'), str(rec.get('ref') or '')
    s0, e0, p0 = fnum(rec.get('start')), fnum(rec.get('end')), fnum(rec.get('peak'))
    pend = {'_note': 'position from contributor; conversion pending'}
    if not CHRRE.match(str(ch)): rec['asm'] = pend; return 'chromosome not 1A to 7D'
    s = s0 if s0 is not None else p0
    if s is None: rec['asm'] = pend; return 'no position in Mb'
    e = e0 if e0 is not None else s
    s, e = min(s, e), max(s, e); iv = (s0 is not None and e0 is not None and e0 != s0)
    if ref.startswith('RefSeq v1'):
        asm_in, other = 'RefSeq v1.0', 'RefSeq v2.1'
    elif ref == 'RefSeq v2.1':
        asm_in, other = 'RefSeq v2.1', 'RefSeq v1.0'
    else:
        rec['asm'] = pend; return 'assembly "%s" is not converted automatically' % ref
    if relift.beyond(asm_in, ch, s, e):
        rec['asm'] = pend; return 'position lies past the end of %s on %s' % (ch, asm_in)
    def box(c, flag, a, b, interval):
        d = {'chr': c, 'flag': flag}
        d.update({'start': a, 'end': b} if interval else {'peak': a}); return d
    asm = {asm_in: box(ch, 'as_reported', s, e, iv)}
    if asm_in == 'RefSeq v1.0':
        res = L.lift(ch, s, e, relift.anc, relift.v21)
        if 'start' in res and not relift.beyond('RefSeq v2.1', res.get('chr', ch), res['start'], res['end']):
            asm['RefSeq v2.1'] = box(res.get('chr', ch), 'converted from RefSeq v1.0', res['start'], res['end'], iv)
    else:
        res = L.lift(ch, s, e, relift.rev, relift.ref)
        if 'start' in res and not relift.beyond('RefSeq v1.0', res.get('chr', ch), res['start'], res['end']):
            asm['RefSeq v1.0'] = box(res.get('chr', ch), 'converted from RefSeq v2.1', res['start'], res['end'], iv)
    tmp = {'chr': ch, 'ref': ref if ref in ('RefSeq v1.0', 'RefSeq v2.1') else 'RefSeq v1.0', 'start': s0, 'end': e0, 'peak': p0, 'asm': asm}
    try: relift.fix(tmp)
    except Exception as ex: report.append('  cultivar conversion failed (%s)' % ex)
    rec['asm'] = tmp['asm']
    return ''

def clean(v):
    return {k: x for k, x in v.items() if x is not None}

def short_of(cit, doi):
    m = re.match(r'\s*([A-Z][^\s,;()]+)(?:\s+(?:et al\.?|and [A-Z][^\s,;()]+))?[^()]*\((\d{4})\)', cit or '')
    return '%s et al. (%s)' % (m.group(1), m.group(2)) if m else ('doi:' + doi if doi else '')

def add_source(src, rec):
    if not src: return
    cit = src.get('citation') or ''
    doi = re.sub(r'^https?://(dx\.)?doi\.org/', '', src.get('url') or '')
    if re.match(r'^doi:', cit, re.I) and doi in CIT: cit = CIT[doi] + ' https://doi.org/' + doi
    elif doi in CIT: cit = CIT[doi] + ' https://doi.org/' + doi
    C['sources'][src['id']] = {'citation': cit, 'url': src.get('url') or '', 'short': short_of(cit, doi)}
    if re.match(r'^doi:', cit, re.I): report.append('  citation still a placeholder for %s: look it up in Crossref and pass --citations' % doi)
    pid = 'PA_CM_' + src['id']
    if not any(r.get('id') == pid for r in C['new']):
        C['new'].append({'id': pid, 'disease': rec.get('disease', ''), 'type': rec.get('cls', ''), 'authors': short_of(cit, doi), 'title': cit,
                         'journal': '', 'link': src.get('url') or '', 'check': 'S', 'in_atlas': True, 'status': 'Added to atlas',
                         'assignee': '', 'where': '', 'notes': 'community contribution'})
        NEWIX[pid] = len(C['new']) - 1

for d in APP:
    kind, rid, sub = d['kind'], d.get('id'), d.get('sub')
    line = '%s %s %s (%s)' % (kind, rid, sub, d.get('by'))
    if kind == 'flag':
        report.append(line + ': flag only, record untouched (' + str(d.get('flag')) + ')'); applied.append(d.get('_id')); continue
    if kind == 'new':
        rec = copy.deepcopy(d['record']); rec['id'] = rid
        note = place(rec)
        add_source(d.get('source'), rec)
        if rid in NEWIX: C['new'][NEWIX[rid]] = rec
        else: NEWIX[rid] = len(C['new']); C['new'].append(rec)
        writeback[rid] = rec['asm']
        report.append(line + ': new record placed' + (' (' + note + ')' if note else ''))
    else:  # edit
        patch = copy.deepcopy(d.get('patch') or {})
        base = d.get('base') or {}
        tgt = C['new'][NEWIX[rid]] if rid in NEWIX else C['edits'].setdefault(rid, {})
        cur = {k: tgt.get(k, base.get(k)) for k in ('chr', 'ref', 'start', 'end', 'peak')}
        for k in ('chr', 'ref', 'start', 'end', 'peak'):
            if k in patch: cur[k] = patch[k]
        note = ''
        if any(k in patch for k in ('chr', 'ref', 'start', 'end', 'peak')):
            tmp = dict(cur); note = place(tmp); patch['asm'] = tmp['asm']; writeback[rid] = tmp['asm']
        else:
            patch.pop('asm', None)
        newce = [e for e in (patch.pop('ce', None) or []) if e.get('sub') == sub]
        have = tgt.get('ce') or []
        tgt.update({k: v for k, v in patch.items() if k not in ('updated_by',)})
        tgt['ce'] = have + [e for e in newce if not any(h.get('sub') == e.get('sub') for h in have)]
        report.append(line + ': edit of ' + ', '.join(k for k in patch if k not in ('asm', 'updated_at', 'updated_by')) + (' (' + note + ')' if note else ''))
    applied.append(d.get('_id'))

C['updated'] = time.strftime('%Y-%m-%d')
print('\n'.join(report) or 'nothing to apply')
print('approved documents applied:', len(applied), '| community.json: %d edited records, %d new entries, %d sources' % (len(C['edits']), len(C['new']), len(C['sources'])))
if not DRY:
    os.makedirs(os.path.dirname(P), exist_ok=True)
    json.dump(C, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    out = os.path.join(HERE, 'last_run'); os.makedirs(out, exist_ok=True)
    json.dump({'mark_applied': applied, 'asm': writeback}, open(os.path.join(out, 'asm_writeback.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print('wrote', P, '| writeback', os.path.join(out, 'asm_writeback.json'))
