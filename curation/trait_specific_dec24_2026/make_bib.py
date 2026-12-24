"""Build WheatBase_papers_to_download.bib (for Zotero) from download_list.csv.

Every entry comes from the Crossref record of the paper's DOI, read with the literature helpers of the
Claude Science plugin (verify_dois(..., full=True): title, authors, journal, year, volume, issue, pages).
The records are cached in bib_crossref_cache.json, so the script runs offline once the cache is full.
The Crossref record is compared with the citation held in the atlas (first author, year); a disagreement
is written to bib_check.csv and the entry is tagged "check DOI" in Zotero.

Sources whose DOI the atlas holds only in part (cut at a bracket or slash) get a DOI from the file name of the
paper on the owner's Mac (FROM_FILE_NAME) or from a title search whose result matched every word of the
title fragment and the year (FROM_TITLE_SEARCH); both are tagged "check DOI".  The rest are listed in
bib_unresolved.csv with the hints that exist.

Run:  python3 make_bib.py [helpers_load.py]   (helpers_load.py exec()s the plugin's sci-core-lit-review kernel.py;
needed only when the cache lacks a DOI)
"""
import csv, os, re, sys, time, json, unicodedata, collections, html

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = HERE + '/bib_crossref_cache.json'
cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}

rows = list(csv.DictReader(open(HERE + '/download_list.csv', encoding='utf-8')))
DOI = re.compile(r'10\.\d{4,9}/[^\s"\'<>]+')

# DOI read from the name of the paper file that the loci were taken from (the atlas holds only a cut DOI)
FROM_FILE_NAME = {
    'EX_10_1016_S1002_0160_21': '10.1016/j.ygeno.2022.110358',   # 10.1016_j.ygeno.2022.110358.pdf
    'EX_10_6084_M9_FIGSHARE': '10.1371/journal.pone.0114066',    # pone.0114066.s002.docx (supplement of that PLOS ONE paper)
    'EX_10_1590_1984': '10.1590/1984-70332025v25n3a39',          # 1984-70332025v25n3a39.pdf
    'EX_TRKULJA_ET_AL_2011_10_5937_RATPOV1101113T': '10.5937/ratpov1101113t',
    'EX_KATO_ET_AL_2001_10_1007_S001220000494': '10.1007/s001220000494',
}
# DOI from a Crossref title search with the title fragment of the source id (all words of the fragment found, same year)
FROM_TITLE_SEARCH = {
    'EX_0969_DETECTION_OF_LOCI_CONTROLLING_SEED_DORMANCY': '10.1007/s001220000494',
    'EX_0476_USE_OF_RECOMBINANT_SUBSTITUTION_LINES_FOR_G': '10.1023/a:1017530002612',
    'EX_0958_QTL_ANALYSES_FOR_THREE_GRAIN_QUALITY_TRAITS': '10.17221/6191-cjgpb',
    'EX_0567_SATURATION_MAPPING_OF_A_GENE_RICH_RECOMBINA': '10.1093/genetics/154.2.823',
    'EX_0299_MARKER_TRAIT_ASSOCIATION_ANALYSIS_FOR_HEADI': '10.5937/ratpov1101113t',   # same paper as the Trkulja 2011 file-name source
    'EX_0975_QTL_ANALYSIS_OF_BREAD_MAKING_QUALITY_IN_WHE': '10.1007/s001220051420',
    'EX_0548_GENETIC_MAPPING_OF_THE_GENE_AFFECTING_POLYP': '10.1007/bf03194624',
    'EX_1604_CONDITIONAL_QTL_MAPPING_OF_PROTEIN_CONTENT': '10.1007/s12041-012-0190-2',  # year not given in the atlas
}
EXTRA = {**FROM_FILE_NAME, **FROM_TITLE_SEARCH}

def doi_of(r):
    if r['Source ID'] in EXTRA: return EXTRA[r['Source ID']]
    m = DOI.search(r['Link'] or '')
    return m.group(0).rstrip('.,;)') if m else None

# ---------------------------------------------------------------- 1. fill the cache for DOIs it lacks
need = sorted({doi_of(r) for r in rows if doi_of(r) and doi_of(r).lower() not in cache})
# DOIs the atlas holds only in part cannot be looked up
need = [d for d in need if not re.search(r'(/journal|/1984-|\(\d+|m9\.figshare)$', d)]
if need:
    print('looking up', len(need), 'DOIs not in the cache')
    exec(open(sys.argv[1]).read())
    def get_one(d):
        v = {}
        for attempt in range(5):
            try: v = verify_dois([d], full=True)[d]
            except Exception as e: print('retry', d, repr(e)[:100]); time.sleep(30); continue
            if v.get('author_names') or v.get('ok') is False: return v
            time.sleep(65)
        return v
    keep = ('ok', 'title', 'subtitle', 'authors', 'year', 'journal', 'volume', 'issue', 'page', 'author_names', 'retracted', 'other_notices', 'registry', 'error')
    for d in need:
        v = get_one(d); time.sleep(2.5)
        if v.get('ok') and v.get('author_names'):
            cache[d.lower()] = {x: v.get(x) for x in keep if x in v}
            json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        else: print('not in Crossref:', d, v.get('error'))

# ---------------------------------------------------------------- 2. names, text
PARTICLES = {'de', 'del', 'della', 'di', 'da', 'dos', 'das', 'do', 'van', 'von', 'der', 'den', 'ter', 'ten', 'la', 'le', 'el', 'al', 'bin', 'ibn', 'du', 'des', 'st'}
def split_name(full, fams):
    full = full.strip()
    for f in fams:                                   # family names that Crossref printed in the short author list
        if f and full.endswith(' ' + f): return f, full[:-len(f) - 1].strip()
    t = full.split()
    if len(t) == 1: return full, ''
    i = len(t) - 1
    while i > 1 and t[i - 1].lower() in PARTICLES: i -= 1
    return ' '.join(t[i:]), ' '.join(t[:i])

def tex(s):
    s = html.unescape(html.unescape(s or '')).replace('\u00a0', ' ')   # Crossref titles hold entities such as &amp;nbsp;
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s.replace('\\', '').replace('&', r'\&').replace('%', r'\%').replace('#', r'\#').replace('_', r'\_').replace('$', r'\$')

def ascii_key(s):
    return re.sub(r'[^A-Za-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()) or 'Anon'

def atlas_cite(r):
    t = r['Paper']
    y = re.search(r'\((\d{4})\)', t) or re.search(r'\b(19[5-9]\d|20[0-3]\d)\b', t)
    year = int(y.group(1)) if y else None
    first = None
    m = re.match(r'\s*([^(,.]+?)(?:,| et al| \(|$)', t)
    if m and not t.startswith('http') and not DOI.match(t) and not re.match(r'^(EX|DX|GM|SX)_', t): first = m.group(1).strip()
    return first, year

TAG = {
    'No paper or supplement file for this source was found on your Mac': 'no paper file',
    'The file on your Mac does not list these loci by marker or QTL name': 'needs supplementary table',
    'The loci are in the file on your Mac, but the trait is not given beside them (or is given in a form not yet mapped)': 'trait not beside loci',
}

# ---------------------------------------------------------------- 3. one entry per DOI
by_doi = collections.OrderedDict()
unresolved = []
for r in rows:
    d = doi_of(r)
    if not d or d.lower() not in cache: unresolved.append(r); continue
    by_doi.setdefault(d.lower(), []).append(r)

entries, used, check = [], collections.Counter(), []
for dl, rs in by_doi.items():
    m = cache[dl]; r = rs[0]
    fams = [x.strip() for x in re.sub(r' et al\.?$', '', m.get('authors') or '').split(';')]
    au = [split_name(n, fams[i:i + 1] if i < 3 else []) for i, n in enumerate(m['author_names'])]
    first_family = au[0][0] if au else ''
    year = m.get('year')
    key0 = ascii_key(first_family) + str(year or '')
    used[key0] += 1
    key = key0 + ('' if used[key0] == 1 else chr(ord('a') + used[key0] - 1))
    title = ' '.join(filter(None, [m.get('title'), m.get('subtitle')]))
    flags = []
    for x in rs:
        f_first, f_year = atlas_cite(x)
        if x['Source ID'] in FROM_FILE_NAME: flags.append('DOI taken from the file name of the paper (atlas holds a cut DOI)')
        elif x['Source ID'] in FROM_TITLE_SEARCH: flags.append('DOI found by a title search (atlas holds no DOI)')
        elif f_year and year and abs(f_year - year) > 1: flags.append('year differs from the atlas citation (%s vs %s)' % (f_year, year))
        elif f_first and first_family and ascii_key(first_family).lower()[:5] not in ascii_key(x['Paper']).lower(): flags.append('first author differs from the atlas citation')
    flags = list(dict.fromkeys(flags))
    for fl in flags: check.append((';'.join(x['Source ID'] for x in rs), dl, fl, r['Paper'][:140], '%s (%s) %s' % (first_family, year, title[:90])))
    tags = ['WheatBase download'] + list(dict.fromkeys(TAG[x['Why the trait is missing']] for x in rs)) + (['check DOI'] if flags else [])
    notes = []
    for x in rs:
        n = 'WheatBase source %s; %s loci still generic; to download: %s' % (x['Source ID'], x['Loci still generic'], x['What to download'])
        if x['Note']: n += '. ' + x['Note']
        notes.append(n)
    note = ' | '.join(notes) + ''.join('. CHECK: ' + fl for fl in flags)
    if m.get('other_notices'):
        note += '. Crossref lists a %s for this paper' % ', '.join(sorted({n['type'] for n in m['other_notices']}))
    pages = (m.get('page') or '').replace('-', '--')
    f = collections.OrderedDict()
    f['author'] = ' and '.join(('%s, %s' % (tex(a), tex(g)) if g else '{%s}' % tex(a)) for a, g in au) or None
    f['title'] = '{%s}' % tex(title)
    f['journal'] = tex(m.get('journal') or '') or None
    f['year'] = str(year) if year else None
    f['volume'] = tex(m.get('volume') or '') or None
    f['number'] = tex(m.get('issue') or '') or None
    f['pages'] = tex(pages) or None
    f['publisher'] = 'Research Square (preprint)' if (not f['journal'] and doi_of(r).startswith('10.21203/')) else None
    f['doi'] = doi_of(r)
    f['url'] = 'https://doi.org/' + f['doi']
    f['keywords'] = ', '.join(tags)
    f['note'] = tex(note)
    kind = 'article' if f['journal'] else 'misc'
    entries.append('@%s{%s,\n%s\n}\n' % (kind, key, ',\n'.join('  %s = {%s}' % (k, v) for k, v in f.items() if v)))

head = ('%% Encoding: UTF-8\n'
        '%% WheatBase: %d papers still needed for specific trait names (24 Dec 2026).\n'
        '%% Zotero: File > Import, then select all items and use "Find Available PDF".\n'
        '%% Tags: "WheatBase download" plus one of: no paper file / needs supplementary table / trait not beside loci;\n'
        '%% "check DOI" marks the entries whose DOI was not given in full by the atlas (see bib_check.csv).\n\n') % len(entries)
open(HERE + '/WheatBase_papers_to_download.bib', 'w', encoding='utf-8').write(head + '\n'.join(entries))
with open(HERE + '/bib_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['Source ID', 'DOI', 'Check', 'Atlas citation', 'Crossref record']); w.writerows(check)
HINT = {
    'EX_10_1371_JOURNAL': 'PLOS ONE paper; file is called Paper.pdf; MTAs for spike and grain morphology (Axiom 35K markers), India/UK. Send the PDF or the title.',
    'EX_10_1016_S2095_3119_15': 'Journal of Integrative Agriculture 2015; file 065_Jing-lan_ZHAO_20.pdf (Table 4, P <= 0.01).',
    'EX_10_4141_CJPS0820_TXT': 'Canadian Journal of Plant Science (file 10.4141_CJPS0820.txt); DOI cut.',
    'GM_Gaurav2026': 'Gaurav A, Singh R, Singh VK ... (2026) "Multi-locus GWAS to unravel the..."; title and journal cut.',
    'EX_285_A_BLANCO_2002_D_TXT': 'Blanco A et al., 2002; title unknown.',
    'EX_10_1016_J_JIA_2026_0_TXT': 'Journal of Integrative Agriculture 2026 (file 10.1016_j.jia.2026.0...); DOI cut.',
}
with open(HERE + '/bib_unresolved.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['Source ID', 'Paper (as in the atlas)', 'Loci still generic', 'What is known'])
    for r in unresolved:
        w.writerow([r['Source ID'], r['Paper'], r['Loci still generic'], HINT.get(r['Source ID'], '')])
print('entries', len(entries), '| rows covered', sum(len(v) for v in by_doi.values()), '| check', len(check), '| unresolved', len(unresolved))
