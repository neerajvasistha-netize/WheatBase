import json,re,collections,os,html
exec(open('filt.py').read())
P=json.load(open('pm_recs.json')); H=json.load(open('pm_hits.json'))
CR=json.load(open('cr_recs.json')) if os.path.exists('cr_recs.json') else {}
rows=[]; seen_d=set(); seen_t=set(); stats=collections.Counter()
def auth(a):
    a=[x for x in a if x]
    return ', '.join(a[:3])+(' et al.' if len(a)>3 else '')
for r in P.values():
    why=keep(r['title'],r['abstract'],r['journal'],r['pt'])
    d=r['doi'].lower(); t=norm(r['title'])
    if not why and (d in AD or t in AT): why='in atlas'
    stats[why or 'kept']+=1
    if why: continue
    seen_d.add(d); seen_t.add(t)
    rows.append(dict(group=classify(r['title'],r['abstract'],H[r['pmid']][0]),title=re.sub(r'\s+',' ',r['title']).strip().rstrip('.'),authors=auth(r['authors']),
        year=int(r['year']) if str(r['year']).isdigit() else None,journal=r['journal'],mtype=mtype(r['title']+' '+r['abstract']),
        doi=r['doi'],pmid=r['pmid'],pmcid=r['pmcid'],src='PubMed'))
cst=collections.Counter()
for d,p in CR.items():
    t=p.get('title') or ''
    if p.get('type') not in (None,'journal-article'): cst['not article']+=1; continue
    if not re.search(WH,t,re.I): cst['no wheat in title']+=1; continue
    t=html.unescape(re.sub(r'<[^>]+>','',html.unescape(t))).strip()
    if not re.search(r"\bqtls?\b|quantitative trait|gwas|genome-wide association|association (mapping|analysis|stud)|linkage|fine[- ]mapp|map-based|positional cloning|bulked segregant|\bbsa\b|bsr-seq|qtl-seq|\bloci\b|\blocus\b|gene mapping|(mapping|mapped|tagging|localization|location)( of| the)? .{0,40}\bgenes?\b|marker-trait|\bmtas?\b|\bqtns?\b|candidate genes?|genetic (dissection|mapping|architecture)|molecular (mapping|tagging|markers? (linked|for|associated))|chromosomal location",t,re.I): cst['no mapping in title']+=1; continue
    if re.search(r"wheatgrass|thinopyrum intermedium|kernza|soil|satellite|modis|remote sensing|evapotranspiration|editorial|land use|crop model|population structure of|genomic[- ]enabled prediction|genomic prediction|genomic selection|marker development only",t,re.I) and not re.search(r"\bqtl|association (mapping|analysis|stud)|gwas",t,re.I): cst['off-topic']+=1; continue
    if re.search(r"wheatgrass|kernza|soil|satellite|modis|editorial",t,re.I): cst['off-topic']+=1; continue
    why=keep(t,'',p.get('journal',''))
    if not why and (d in AD or norm(t) in AT): why='in atlas'
    if not why and (d in seen_d or norm(t) in seen_t): why='dup PubMed'
    cst[why or 'kept']+=1
    if why: continue
    seen_d.add(d); seen_t.add(norm(t))
    rows.append(dict(group=classify(t,'', 'Other agronomic traits (check)'),title=re.sub(r'\s+',' ',t).strip().rstrip('.'),authors=auth(p.get('author_names') or p.get('authors') or []) if isinstance(p.get('author_names') or p.get('authors'),list) else (p.get('authors') or ''),
        year=p.get('year'),journal=p.get('journal') or p.get('journal_q'),mtype=mtype(t),doi=p['doi'],pmid='',pmcid='',src='Crossref'))
print(stats); print(cst); print(len(rows)); print(collections.Counter(r['group'] for r in rows))
json.dump(rows,open('rows.json','w'))
