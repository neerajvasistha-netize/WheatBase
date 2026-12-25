"""Trait reader for class Other agronomic traits (25 Dec 2026).
Wraps ../trait_specific_dec24_2026/engine.py (own wording, QTL-name code, trait column, trait code on the table row) and adds one thing:
a trait that the paper itself defines (an abbreviation with its full name, or a clean single-trait wording on the record) but that no atlas class covers yet
becomes a NEW class named as the paper words it, provided the wording names one trait. Wordings that name two traits, statistics, models or table labels are refused."""
import os, re, sys, collections
ENG = os.path.abspath(os.path.dirname(__file__) + '/../trait_specific_dec24_2026')
sys.path.insert(0, ENG); os.chdir(ENG)
import engine, lib, alias, abbr, lines, join
STOP_CODES = set('''MLM GLM CMLM FarmCPU BLINK SUPER MLMM FDR LOD PVE SNP QTL QTLs GWAS LD MAF BLUE BLUP BLUPs PCA RIL RILs DH DHs MTA MTAs GS GP SD SE CV ANOVA LSD df
Chr CM cM Mb Kb bp Pos NS ns SV KASP PCR DNA RNA QQ EMMAX GEMMA TASSEL GAPIT GLM1 MAS CIM SIM ICIM IM CI H2 h2 R2 r2 Adj AIC BIC P E1 E2 E3 E4 Env Rep'''.split())
BADWORD = re.compile(r"\b(significan|signific|table|figure|analysis|population|environment|marker|markers|qtl|gwas|locus|loci|snp|snps|association|associated|model|models|mapping|linkage|genotype|genotypes|"
                     r"accession|accessions|panel|statistic|statistics|probability|p[- ]value|threshold|permutation|heritab|variance|correlation|regression|effect size|allele|haplotype|chromosome|position|"
                     r"supplementary|dataset|data set|method|methods|results|study|studies|versus|vs\.?|between|compared|using|detected|identified|reported|candidate|gene|genes|"
                     r"principal component|bonferroni|false discovery|cross|derived|lines?|cultivars?|varieties)\b", re.I)
import oa_curated
def new_name(full):
    """class for a wording from the reviewed list only (existing class or a vetted new one); anything else is refused"""
    return oa_curated.lookup(re.sub(r'\s*;\s*environments?:.*$', '', full or ''))
NEW = {}     # new class name -> number of uses (filled while resolving)
def lookup_or_new(full, allow_new=True):
    c = alias.lookup(full) or alias.lookup(re.sub(r'^(and|the|of|or)\s+', '', full))
    if c: return c
    if allow_new:
        n = new_name(full)
        if n:
            c = alias.lookup(n) or n
            return c
    return None
_ctx = engine._ctx
def ctx(sid):
    if sid in _ctx: return _ctx[sid]
    rule = engine.RULES.get(sid, {})
    lex = {}
    for ab, v in abbr.harvest(sid).items():
        if ab in STOP_CODES or ab.upper() in STOP_CODES: continue
        full = v[0][0]
        c = lookup_or_new(full)
        if c: lex[ab] = (c, full)
    for ab, v in rule.get('codes', {}).items():
        lex[ab] = (v[0], v[1] if len(v) > 1 else v[0]) if isinstance(v, tuple) else (v, v)
    for ab in rule.get('drop', ()): lex.pop(ab, None)
    ci = {k.lower(): v for k, v in lex.items()}
    c = dict(rule=rule, lex=lex, lexl=ci, ix=lines.index(sid) if rule.get('mode', 'both') != 'name' else None)
    _ctx[sid] = c
    return c
engine.ctx = ctx
_orig_clean = engine.clean_wording
def clean_wording(r):
    cl = _orig_clean(r)
    if cl: return cl
    cands = [lib.cand(r)]
    m = engine.NOTEW.search(r.get('note') or '')
    if m: cands.append(m.group(1))
    for w in cands:
        w = (w or '').strip()
        if not w or w in lib.UMB or w.split(';')[0].strip() in lib.UMB: continue
        n = new_name(w)
        if n: return alias.lookup(n) or n
    return None
engine.clean_wording = clean_wording
for _s, _r in oa_curated.NAME_RULES.items(): engine.RULES.setdefault(_s, {})['name'] = _r
for _s, _c in oa_curated.CODES.items(): engine.RULES.setdefault(_s, {}).setdefault('codes', {}).update(_c)
import sections as _sec
_sec.EXPLICIT.update(oa_curated.NEWC)
resolve = engine.resolve

# ---------------------------------------------------------------------------------------------------------
# Fallback: read the trait from the cells of the paper's table row(s) that hold the record's marker or QTL name.
# Cells are the tab- or space-separated pieces of the row; a cell counts only when it names one atlas class (paper code, atlas alias, reviewed list),
# after trailing environment tags (_F, _E1, _2013 ...) are removed. Several different traits on the rows -> not decided.
CONDITION = {'Drought stress', 'Heat stress', 'Salinity stress', 'Cold and frost stress', 'Waterlogging stress', 'Phenology (trait not stated)',
             'Grain quality', 'Yield components (trait not stated)', 'Spike and grain traits (trait not stated)', 'Other agronomic traits'}
_CHR = re.compile(r'^(?:chr(?:omosome)?\.?\s*)?[1-7][ABD][SL]?(?:\.\d+)?$|^UN$|^UPOS$|^\d+$', re.I)
def _variants(cell):
    c = cell.strip(' ()[]*')
    out = [c]
    c2 = re.sub(r'^[Qq]\.?(?=[A-Z])', '', c)
    if c2 != c: out.append(c2)
    x = c2
    for _ in range(4):
        y = re.sub(r'(?:[_\-.](?:[A-Za-z]{0,6}\d{0,4}|HRatio|Ratio|Mean|BLUP|BLUE|Pooled|All|WW|WS|DS|HS|NS|LN|HN|Con|Ctrl|Control|Stress|Trt|Rep\d*|Env\d*|E\d+|Y\d+|S\d+|[12]\d{3}))$', '', x)
        if y == x or len(y) < 2: break
        out.append(y); x = y
    return out
SAFE_CODES = {'PH', 'TGW', 'TKW', 'HD', 'DH', 'DTH', 'DTM', 'DTA', 'DTF', 'GY', 'SL', 'SNS', 'GNS', 'KNS', 'GPC', 'TN', 'SPAD'}
GENERIC1 = {'width', 'length', 'perimeter', 'area', 'weight', 'height', 'number', 'yield', 'content', 'diameter', 'ratio', 'index', 'score', 'rate', 'mean', 'time', 'size'}
def cell_class(cell, lex, lexl):
    rc = oa_curated.ratio_class(cell)
    if rc: return rc
    """paper-defined codes first; atlas aliases only for a full wording (not a bare short code, not a one-word generic like Width) or a universal wheat code"""
    for v in _variants(cell):
        if v in lex: return lex[v][0]
        if v.lower() in lexl and len(v) >= 2: return lexl[v.lower()][0]
    for v in _variants(cell):
        word = bool(re.search(r'[a-z]{4}', v)) and v.lower() not in GENERIC1 and len(v) >= 5
        if word or v in SAFE_CODES:
            c = oa_curated.lookup(v) or alias.lookup(v)
            if c: return c
    return None
def rowcell(r):
    sid = r['source']; c = ctx(sid)
    ix = c['ix'] or lines.index(sid); LL = lines.lines_of(sid)
    ks = [k for k in join.keys_of(r)]
    for k in (r.get('name'), r.get('marker')):
        if k and len(k.strip()) >= 4 and k.strip() not in ks: ks.append(k.strip())
    nl = lines.hits(sid, ks, ix)
    found = collections.OrderedDict(); n_lines = 0
    for n in nl:
        kind, bn, i, t = LL[n]
        if not lines.table_like(kind, t): continue
        n_lines += 1
        for cell in re.split(r'\t|\s{2,}', t):
            cell = cell.strip()
            if not cell or cell in ks or _CHR.match(cell) or len(cell) < 2 or len(cell) > 70: continue
            if not re.search(r'[A-Za-z]{2}', cell) or sum(ch.isdigit() for ch in cell) > 4: continue
            if re.fullmatch(r'[A-Za-z]{1,6}(?:[-/+][A-Za-z]{1,6}){2,}', cell) and cell.upper() == cell: continue      # a list of several trait codes, not one trait
            if cell.upper() in ('SNP', 'SNPS', 'QTL', 'QTLS', 'MTA', 'MTAS'): continue
            cl = cell_class(cell, c['lex'], c['lexl'])
            if cl: found.setdefault(cl, cell)
    if len(found) > 1:
        keep = [cl for cl in found if cl not in CONDITION]
        found = collections.OrderedDict((cl, found[cl]) for cl in keep) if keep else found
    if len(found) == 1:
        (cl, cell), = found.items(); return [(cl, cell, 'table row cell')], ''
    if len(found) > 1: return [], 'several traits in table row cells: ' + ', '.join(found)
    return [], 'no trait found in paper text'
def nameprefix(r):
    """the QTL / locus name starts with a trait code that this paper defines (lexicon harvested from its own text or its reviewed rule)"""
    c = ctx(r['source']); nm = (r.get('name') or '').strip()
    if not nm or not c['lex']: return None
    m = re.match(r'^[Qq]?[.\s]?([A-Za-z]{1,10})', nm)
    toks = []
    if m: toks.append(m.group(1))
    for t in re.split(r'[_.\-:/ ]', nm)[:2]:
        t = re.sub(r'^[Qq]\.?(?=[A-Z])', '', t)
        if t and t not in toks: toks.append(t)
    for t in toks:
        for v in (t, t.upper(), t.lower()):
            if v in c['lex']: return c['lex'][v]
            if v.lower() in c['lexl']: return c['lexl'][v.lower()]
    return None
_resolve0 = engine.resolve
def _resolve_inner(r):
    out, why = _resolve0(r)
    if out: return out, why
    if why.startswith('trait column wording not in alias'): pass
    d = nameprefix(r)
    if d: return [(d[0], d[1], 'trait code at the start of the locus name')], ''
    out2, why2 = rowcell(r)
    return (out2, why2) if out2 else (out, why if why.startswith(('trait column', 'several')) and not why2.startswith('several') else why2)


# An umbrella atlas class is replaced by the specific trait when the paper's own wording names it
SPECIFIC = {('Biomass and straw yield', 'aboveground biomass'): 'Aboveground biomass', ('Biomass and straw yield', 'above-ground biomass'): 'Aboveground biomass',
            ('Biomass and straw yield', 'biological yield'): 'Biological yield', ('Biomass and straw yield', 'straw yield'): 'Straw yield',
            ('Biomass and straw yield', 'dry biomass'): 'Dry biomass', ('Biomass and straw yield', 'total biomass'): 'Total biomass'}
SRC_SPECIFIC = {('EX_10_3389_FPLS_2022_1098560', 'Stress tolerance index'): 'Thousand grain weight stress tolerance index under drought'}
def resolve(r):
    out, why = _resolve_inner(r)
    if not out: return out, why
    new = []
    for cl, lab, how in out:
        k = (cl, (lab or '').strip().lower())
        c2 = SPECIFIC.get(k, cl)
        c2 = SRC_SPECIFIC.get((r['source'], c2), c2)
        new.append((c2, lab, how))
    return new, why
