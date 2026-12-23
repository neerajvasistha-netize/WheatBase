#!/usr/bin/env python3
"""First-author affiliation of every paper whose records have no experiment location (23 Dec 2026).

Input : missing_sources.tsv (source id, DOI or other URL, citation; made from the live page's records)
Output: openalex_works.json   source id -> {oa_id, doi, title, year, first_author, raw_affiliations, inst_ids, how}
        openalex_inst.json    OpenAlex institution id -> {name, city, region, country, country_code}
Method: OpenAlex works by DOI (batches of 40), then by title search for papers without a DOI; a match is kept
        only if the publication year is within one year of the citation and the first author's family name
        agrees with the citation. Nothing else is guessed. Re-running reuses the cache files."""
import csv, json, os, re, sys, time, unicodedata, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
API = 'https://api.openalex.org'
W = os.path.join(HERE, 'openalex_works.json'); I = os.path.join(HERE, 'openalex_inst.json')
works = json.load(open(W)) if os.path.exists(W) else {}
inst = json.load(open(I)) if os.path.exists(I) else {}
rows = list(csv.DictReader(open(os.path.join(HERE, 'missing_sources.tsv'), encoding='utf-8'), delimiter='\t'))

def get(url, tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'WheatBase-curation'}), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504): time.sleep(2 + 3 * k); continue
            if e.code == 404: return None
            raise
        except Exception:
            time.sleep(2 + 3 * k)
    return None

def fold(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z ]+', ' ', s).split()

def cite_parts(c):
    """family name of the first author, year and title from a citation such as 'Kumar M, He X (2024) Title. Journal 18:e1'"""
    m = re.match(r"\s*([^\s,.(]+(?:[- ][A-Z][a-z]+)?)", c)
    fam = fold(m.group(1)) if m else []
    y = re.search(r'\((\d{4})[a-z]?\)|\b((?:19|20)\d{2})\b', c)
    year = int(y.group(1) or y.group(2)) if y else None
    t = re.search(r'\(\d{4}[a-z]?\)[.,]?\s*(.+?)(?:\.\s+[A-Z][^.]{2,80}\s+\d|\.\s+[A-Z][^.]*$|$)', c)
    title = t.group(1).strip(' .') if t else ''
    return fam, year, title

def first_author(w):
    for a in w.get('authorships') or []:
        if a.get('author_position') == 'first':
            return a
    return (w.get('authorships') or [None])[0]

def agrees(fam, a):
    """family name from the citation appears among the OpenAlex first author's name parts (either order)"""
    if not fam or not a: return None
    parts = set(fold(a.get('raw_author_name') or '') + fold((a.get('author') or {}).get('display_name') or ''))
    return any(f in parts for f in fam)

def pack(w, how):
    a = first_author(w) or {}
    return {'oa_id': w.get('id'), 'doi': (w.get('doi') or '').replace('https://doi.org/', ''), 'title': w.get('title'), 'year': w.get('publication_year'),
            'first_author': (a.get('author') or {}).get('display_name'), 'raw_author_name': a.get('raw_author_name'), 'position': a.get('author_position'),
            'raw_affiliations': a.get('raw_affiliation_strings') or [],
            'inst_ids': [i['id'].rsplit('/', 1)[1] for i in a.get('institutions') or []],
            'inst_countries': [i.get('country_code') for i in a.get('institutions') or []], 'n_authors': len(w.get('authorships') or []), 'how': how}

SEL = 'id,doi,title,publication_year,authorships'
# 1. by DOI
todo = [r for r in rows if r['doi'] and r['source_id'] not in works]
by_doi = {}
for r in todo: by_doi.setdefault(r['doi'].lower().rstrip('.,;)'), []).append(r['source_id'])
dois = list(by_doi)
print('DOI lookups:', len(dois))
for i in range(0, len(dois), 40):
    chunk = dois[i:i + 40]
    q = '|'.join(urllib.parse.quote(d, safe='/.-_') for d in chunk)
    d = get(f'{API}/works?filter=doi:{q}&per-page=50&select={SEL}')
    got = {}
    for w in (d or {}).get('results', []):
        got[(w.get('doi') or '').replace('https://doi.org/', '').lower()] = w
    for doi in chunk:
        w = got.get(doi)
        if w is None:  # the batch may have failed on one odd DOI: try it alone
            d1 = get(f'{API}/works?filter=doi:{urllib.parse.quote(doi, safe="/.-_")}&per-page=2&select={SEL}')
            res = (d1 or {}).get('results', [])
            w = res[0] if res else None
        for sid in by_doi[doi]:
            works[sid] = pack(w, 'doi') if w else {'how': 'doi', 'oa_id': None}
    json.dump(works, open(W, 'w'))
    print(f'  {min(i + 40, len(dois))}/{len(dois)}', flush=True)
    time.sleep(0.3)

# 2. by title for papers without a DOI
nod = [r for r in rows if not r['doi'] and r['source_id'] not in works]
print('title lookups:', len(nod))
for k, r in enumerate(nod):
    fam, year, title = cite_parts(r['citation'])
    if len(title) < 25 or not year:
        works[r['source_id']] = {'how': 'title', 'oa_id': None, 'why': 'no usable title in the citation'}; continue
    q = urllib.parse.quote(re.sub(r'[^\w\s-]', ' ', title)[:200])
    d = get(f'{API}/works?search={q}&per-page=5&select={SEL}')
    best = None
    for w in (d or {}).get('results', []):
        ty = w.get('publication_year')
        if ty is None or abs(ty - year) > 1: continue
        a = first_author(w)
        if not agrees(fam, a): continue
        tw = set(fold(w.get('title') or '')); tc = set(fold(title))
        if tc and len(tw & tc) / len(tc) >= 0.8: best = w; break
    works[r['source_id']] = pack(best, 'title') if best else {'how': 'title', 'oa_id': None, 'why': 'no match with the same year, first author and title'}
    if k % 25 == 0: json.dump(works, open(W, 'w')); print(f'  {k}/{len(nod)}', flush=True)
    time.sleep(0.15)
json.dump(works, open(W, 'w'))

# 3. institution geography
need = sorted({i for w in works.values() for i in (w.get('inst_ids') or [])} - set(inst))
print('institutions to look up:', len(need))
for i in range(0, len(need), 50):
    chunk = need[i:i + 50]
    d = get(f'{API}/institutions?filter=openalex_id:{"|".join(chunk)}&per-page=50&select=id,display_name,geo,country_code,type')
    for x in (d or {}).get('results', []):
        g = x.get('geo') or {}
        inst[x['id'].rsplit('/', 1)[1]] = {'name': x.get('display_name'), 'city': g.get('city'), 'region': g.get('region'), 'country': g.get('country'), 'country_code': x.get('country_code') or g.get('country_code'), 'type': x.get('type')}
    time.sleep(0.2)
json.dump(inst, open(I, 'w'), ensure_ascii=False)
ok = sum(1 for w in works.values() if w.get('oa_id'))
print('works found', ok, 'of', len(rows), '| with a first-author affiliation:', sum(1 for w in works.values() if w.get('raw_affiliations') or w.get('inst_ids')))
