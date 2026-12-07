import json,glob,re,collections,sys
SF='/home/claude/wheatnhr-atlas/web/seed_fields.json'
ids=json.load(open('src_ids.json'));d=json.load(open(SF));recs=d['records']
NOUN=re.compile(r'(lines|accessions|cultivars|landraces|genotypes|varieties|entries|germplasm|wheats?|panel)$',re.I)
BAD=re.compile(r'infer|garbl|guess|assum|by position|scrambl|unclear|uncertain|not stated|cannot|could not',re.I)
def num(n):
  if isinstance(n,(int,float)): return int(n)
  m=re.match(r'\s*(\d[\d,]*)',str(n or '')); return int(m.group(1).replace(',','')) if m else None
def label(p):
  n=num(p.get('panel_n'));u=(p.get('panel_unit') or 'lines').strip();desc=(p.get('panel_desc') or '').strip().rstrip('.').replace('\u2014',', ')
  if n: desc=re.sub(r'^\s*'+re.escape(f'{n:,}')+r'\s+|^\s*'+str(n)+r'\s+','',desc)
  parts=[]
  if n: parts.append(f'{n:,} {u}')
  if desc: parts.append(desc)
  s='Association panel'+(f' ({"; ".join(parts)})' if parts else '')
  bl=(p.get('best_lines') or '').strip()
  if bl: s+=f'; resistant lines: {bl}'
  return s
log=collections.Counter();ch=[];seen=set();inb={}
for f in glob.glob('in/a*.json'):
  for p in json.load(open(f)): inb[p['source']]=f[-8:-5]
for f in sorted(glob.glob('out/a*.json')):
  for p in json.load(open(f)):
    s=p.get('source')
    if s not in ids or s in seen: log['skip src']+=1;continue
    seen.add(s)
    if not p.get('paper_matches',True): log['no match']+=1;continue
    t=p.get('type');per={r['id']:r for r in (p.get('records') or []) if r.get('id')}
    for rid in ids[s]:
      cur=(recs.get(rid) or {}).get('donor','')
      if not cur.startswith('Association panel'): continue
      r=per.get(rid,{});rt=r.get('type') or {'association':'association','biparental':'biparental','other':'other'}.get(t)
      if rt=='association': new=label(p);k='assoc'
      elif rt in('biparental','other'):
        dn=(r.get('donor') or '').strip();txt=' '.join([r.get('comment') or '',r.get('donor_where') or ''])
        if dn and (BAD.search(txt) or ' / ' in dn or ' or ' in dn): dn=''
        new=dn;k=rt+(':donor' if dn else ':blank')
      else: log['mixed-undetermined']+=1;continue
      log[k]+=1
      if new!=cur: recs.setdefault(rid,{})['donor']=new;ch.append([rid,s,cur,new])
if '--dry' not in sys.argv: json.dump(d,open(SF,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(ch,open('changes.json','w'),ensure_ascii=False,indent=0)
print(dict(log),len(ch),'sources',len(seen))
c=collections.Counter(x[3] for x in ch);print(c.most_common(12))
