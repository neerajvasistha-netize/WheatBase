"""Trait reader for the five generalised classes (25 Dec 2026). Wraps ../other_agronomic_traits_dec25_2026/oa_engine.py and adds two readings that use only what the paper itself says:
 1. TABLE CAPTION: the table that lists the locus is titled with ONE trait (e.g. 'QTL for spike extension length ...'); the record takes that trait.
    Captions that name several traits, a group of traits ('traits', 'components') or no trait are refused.
 2. SINGLE-TRAIT PAPER: title and abstract name exactly one trait and nothing else, and the record sits in a locus table (or is a QTL/MTA of the paper).
A trait is only used when the atlas knows it (alias list) or it is in the reviewed list gen_curated.py; nothing else creates a class."""
import os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.abspath(HERE + '/../trait_specific_dec24_2026'); OA = os.path.abspath(HERE + '/../other_agronomic_traits_dec25_2026')
sys.path.insert(0, ENG); sys.path.insert(0, OA); sys.path.insert(0, HERE); os.chdir(ENG)
import oa_engine, oa_curated, alias, lines, join, engine
import gen_curated
UMBR = {'Other agronomic traits', 'Yield components (trait not stated)', 'Grain number (unit not stated)', 'Spike and grain traits (trait not stated)', 'Grain quality',
        'Agronomic / complex trait', 'Yield-related trait (specific trait not stated in the extraction)'}
CONTEXT = set(oa_engine.CONDITION) | UMBR | {'Phenology (trait not stated)'}
GENERIC1 = oa_engine.GENERIC1 | {'protein', 'starch', 'grain', 'spike', 'kernel', 'plant', 'yield', 'quality', 'stress', 'tolerance', 'resistance', 'biomass',
                                 'chlorophyll', 'compactness', 'stability', 'maturity', 'heading', 'flowering', 'senescence', 'spikelets', 'spikelet', 'tillers', 'tillering', 'leaves', 'moisture', 'nitrogen', 'phosphorus', 'sprouting'}
CAP = re.compile(r'^\s*(?:Supplementary\s+)?(?:Table|TABLE|Tab\.)\s*S?(\d+)[.:]?', re.I)
GROUPY = re.compile(r'\b(traits|components|characters|characteristics|parameters|attributes|variables|phenotypes|related)\b|\bcomponent\b', re.I)
LOCUS = re.compile(r'\b(QTL|QTLs|QTN|QTNs|MTA|MTAs|markers?|SNPs?|loci|locus|associat\w+|regions?|GWAS|genomic|haplotypes?|hotspots?|clusters?|intervals?)\b', re.I)
def lookup(span):
    return gen_curated.lookup(span) or oa_curated.lookup(span) or alias.lookup(span)
EDGE = {'the', 'of', 'in', 'at', 'under', 'by', 'for', 'and', 'or', 'on', 'with', 'to', 'a', 'an', 'from', 'mean', 'average', 'total', 'per', 'as', 'is', 'was', 'were', 'between', 'among', 'across', 'during', 'after', 'before', 'than', 'that', 'this', 'its', 'their', 'using', 'based', 'identified', 'detected', 'significant'}
NEXTBAD = {'tolerance', 'toxicity', 'resistance', 'uptake', 'deficiency', 'sensitivity', 'stress', 'fluorescence', 'stability', 'response', 'tolerant', 'susceptibility'}
TIMECTX = {'at', 'during', 'after', 'before', 'from', 'until', 'by', 'post', 'pre'}
def spans(text):
    text = re.sub(r'\([^)]{0,25}\)', ' ', text)                      # (SEL) style abbreviations
    text = re.sub(r'[\u2010\u2011\u2012\u2013\u2014]', '-', text)
    text = re.sub(r'\b(post|pre)-\s*', r'\1 ', text, flags=re.I)        # post-anthesis, pre-anthesis: a stage
    words = re.findall(r"[A-Za-z0-9]+(?:[-'’/][A-Za-z0-9]+)*", text)
    out = []; i = 0
    while i < len(words):
        for L in range(min(7, len(words) - i), 0, -1):
            ws = words[i:i + L]
            if ws[0].lower() in EDGE or ws[-1].lower() in EDGE: continue
            sp = ' '.join(ws); c = lookup(sp)
            if c and L == 1 and (len(sp) < 5 or sp.lower() in GENERIC1) and not gen_curated.lookup(sp): c = None      # a reviewed one-word wording (GMoC) is kept
            if c and L == 1 and i + 1 < len(words) and words[i + 1].lower() in NEXTBAD: c = None      # 'copper tolerance', 'chlorophyll fluorescence' are other traits
            if c and i > 0 and words[i - 1].lower() in TIMECTX: c = None          # 'at anthesis', 'during grain filling': a stage, not the trait of the locus
            if c:
                out.append((sp, c)); i += L; break
        else: i += 1
    return out
IGN = {'candidate', 'gene', 'genes', 'validation', 'marker', 'markers', 'qtl', 'qtls', 'loci', 'locus', 'fine', 'mapping', 'identification', 'characterization', 'characterisation', 'development', 'analysis', 'association', 'associated', 'snp', 'snps', 'gwas', 'kasp', 'caps', 'the', 'its', 'their', 'a', 'an', 'in', 'of', 'for', 'to', 'we', 'which'}
def in_list(text, sp):
    """the span sits in an enumeration with another (possibly unlisted) trait: 'A and B', 'A, B', 'A / B'"""
    m = re.search(r'[\s\-/]+'.join(re.escape(w) for w in sp.split()), text, re.I)
    if not m: return False
    before = text[:m.start()].rstrip(); after = text[m.end():].lstrip()
    if re.search(r'(\band|&|,|/|;)$', before, re.I) and not re.search(r'(\bgene|\bgenes|\bmapping|\bQTLs?|\bvalidation|\bidentification|\bcharacteri[sz]ation|\bdevelopment|\banalysis)\s*(and|,)$', before, re.I): return True
    m2 = re.match(r'(?:\(\w{1,12}\)\s*)?(?:,\s*(?:and\s+)?|and\s+|&\s*|/\s*)(\w+)', after, re.I)
    if m2 and m2.group(1).lower() not in IGN: return True
    return False
def conflict(sp, c):
    l = sp.lower(); cl = c.lower()
    if 'toleran' in l and 'toler' not in cl and 'stress' not in cl: return True
    if re.search(r'spikelet\b', l) and 'spikelet' not in cl: return True
    if 'per spikelet' in l and 'spikelet' not in cl: return True
    return False
def traits_in(text):
    """-> (ordered {class: span}, groupy flag)"""
    found = collections.OrderedDict(); listy = False
    clean = re.sub(r'\([^)]{0,25}\)', ' ', text)
    for sp, c in spans(text):
        if c in CONTEXT: continue
        if conflict(sp, c): listy = True; continue
        mm = re.search(r'[\s\-/]+'.join(re.escape(w) for w in sp.split()) + r'\s+per\s+(\w+)', clean, re.I)
        if mm and not re.search(r'\b' + re.escape(mm.group(1).lower()) + r's?\b', c.lower()): listy = True; continue          # 'grain number per spikelet' is not 'Grain number per spike'
        if in_list(clean, sp): listy = True; continue
        found.setdefault(c, sp)
    return found, (bool(GROUPY.search(text)) or listy)
def _is_cont(t):
    return len(re.findall(r'\S\s{3,}\S', t)) <= 1 and len(re.findall(r'\d+(?:\.\d+)?', t)) <= 3 and len(t.strip()) > 0
def captions_for(r):
    sid = r['source']; c = oa_engine.ctx(sid); ix = c['ix'] or lines.index(sid); LL = lines.lines_of(sid)
    ks = list(join.keys_of(r))
    for k in (r.get('name'), r.get('marker')):
        if k and len(k.strip()) >= 4 and k.strip() not in ks: ks.append(k.strip())
    caps = []
    for n in lines.hits(sid, ks, ix)[:6]:
        kind, bn, i, t = LL[n]
        if not lines.table_like(kind, t): continue
        j = n; num = None; got = None
        while j >= 0 and n - j < 260:
            kd, bn2, i2, t2 = LL[j]
            if kd != kind or bn2 != bn: break
            m = CAP.match(t2)
            if m:
                body = t2.strip()
                k2 = j + 1
                while k2 < len(LL) and k2 - j <= 4 and LL[k2][0] == kind and _is_cont(LL[k2][3]) and not CAP.match(LL[k2][3]): body += ' ' + LL[k2][3].strip(); k2 += 1
                low = body.lower()
                if len(re.sub(r'^\s*table\s*s?\d+\W*', '', low)) < 40 or 'continued' in low or 'cont.' in low:
                    num = num or m.group(1); j -= 1; continue          # a continuation heading: look for the full caption of the same table above
                got = body; break
            j -= 1
        if got: caps.append(got)
    return caps
_title = {}
def paper_head(sid):
    if sid in _title: return _title[sid]
    p = '/home/claude/work/txt/' + sid + '.txt'
    t = open(p, errors='replace').read(60000)
    ls = t.split('\n'); head = ls[1] if len(ls) > 1 else ''
    head = re.sub(r'^.*?\(\d{4}\)\s*', '', head)
    body = re.sub(r'\s+', ' ', t)
    m = re.search(r'\b(Abstract|ABSTRACT|Summary|SUMMARY|Key message)\b', body)
    ab = body[m.start():m.start() + 1800] if m else ''
    _title[sid] = (head, ab); return _title[sid]
def caption_read(r):
    caps = [c for c in captions_for(r) if LOCUS.search(c)]
    if not caps: return None, 'no locus-table caption found'
    res = set(); why = []
    for cap in caps:
        body = re.sub(r'^\s*(?:Supplementary\s+)?(?:Table|TABLE)\s*S?\d+[.:]?\s*', '', cap)
        f, groupy = traits_in(body)
        if groupy and not f: why.append('caption names a group of traits'); res.add(None); continue
        if groupy: why.append('caption names several traits'); res.add(None); continue
        if len(f) == 1: (c, sp), = f.items(); res.add((c, sp))
        elif len(f) > 1: why.append('caption names several traits: ' + ', '.join(f)); res.add(None)
        else: why.append('caption names no known trait: ' + body[:90]); res.add(None)
    if len(res) == 1 and None not in res: (c, sp), = res; return (c, sp, 'table caption'), ''
    return None, '; '.join(dict.fromkeys(why)) or 'captions disagree'
def paper_read(r):
    sid = r['source']; head, ab = paper_head(sid)
    fh, gh = traits_in(head); fa, ga = traits_in(ab)
    allf = collections.OrderedDict(); [allf.setdefault(c, s) for c, s in list(fh.items()) + list(fa.items())]
    if len(fh) == 1 and len(allf) == 1 and not gh: (c, sp), = allf.items(); return (c, sp, 'single-trait paper (title and abstract)'), ''
    return None, 'paper title and abstract name ' + (str(len(allf)) + ' traits' if allf else 'no known trait')
def name_conflict(r, cl):
    """a locus named after another trait (QPpd..., QTgw...) is not given the paper-wide trait"""
    nm = (r.get('name') or '').strip()
    m = re.match(r'^[Qq]\.?([A-Za-z]{3,8})[.\-_]', nm)
    if not m: return False
    c2 = alias.lookup(m.group(1)) or alias.lookup(m.group(1).upper())
    return bool(c2 and c2 != cl and c2 not in CONTEXT)
GENERIC_CODES = {'tl', 'tls', 'tn', 'mta', 'mtas', 'qtl', 'mq', 'qtn', 'gwas', 'sv', 'snp'}
def name_unknown_code(r, cl):
    """a paper-wide single trait is not given to a locus whose own name carries a trait code (QGw..., QFlan...) that does not resolve to that same trait"""
    nm = (r.get('name') or '').strip()
    m = re.match(r'^[Qq]\.?([A-Za-z]{2,8})[.\-_\d]', nm)
    if not m or m.group(1).lower() in GENERIC_CODES: return False
    code = m.group(1)
    c2 = alias.lookup(code) or alias.lookup(code.upper()) or oa_engine.ctx(r['source'])['lex'].get(code)
    if isinstance(c2, (tuple, list)): c2 = c2[0]
    return c2 != cl
_resolve0 = oa_engine.resolve
WORDS = {'of', 'and', 'the', 'in', 'for', 'recorded', 'with', 'at', 'on', 'to', 'by', 'from', 'were', 'was', 'is', 'as', 'or', 'between', 'among'}
def bad_name(r):
    """a locus name that is not a locus: a word cut from the text, a trait abbreviation read as a locus, a gene identifier or a candidate-gene symbol"""
    nm = (r.get('name') or '').strip().strip(',;.')
    if not nm: return 'locus name empty'
    if nm.lower() in WORDS: return 'locus name is a word cut from the text'
    if re.fullmatch(r'[A-Za-z]{1,6}', nm) and not re.fullmatch(r'[1-7][ABD][SL]?', nm, re.I): return 'locus name is an abbreviation, not a locus'
    if (r.get('name') or '').strip().endswith(','): return 'locus name is a table fragment'
    if re.match(r'^(TraesCS|TRIAE_CS|Traes_)', nm): return 'record is a gene identifier (candidate gene), not a marker or QTL'
    if re.match(r'^Ta[A-Z]', nm): return 'record is a gene symbol, not a marker or QTL'
    return ''
def resolve(r):
    out, why = _resolve0(r)
    if out: return out, why
    if not why.startswith(('no trait found', 'several traits in table', 'trait column')): return out, why
    bn = bad_name(r)
    if bn: return out, why + ' | ' + bn
    d, w1 = caption_read(r)
    if d and not name_conflict(r, d[0]): return [(d[0], d[1], d[2])], ''
    if d: w1 = 'locus name starts with the code of another trait'
    if w1.startswith('no locus-table caption'):
        d2, w2 = paper_read(r)
        if d2 and not name_conflict(r, d2[0]) and not name_unknown_code(r, d2[0]): return [(d2[0], d2[1], d2[2])], ''
    return out, (why + ' | ' + w1) if w1 else why
