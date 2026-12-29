"""Browser test: for sample genes whose Ensembl canonical transcript is not .1 (plus some that are), open the Sequence tools in the page
(Playwright, headless Chromium), paste the gene sequence named with its ID, press Analyse and predict gene structure, and compare the
annotated component counts shown (exons, introns, exons with 5' UTR / CDS / 3' UTR) and the transcript name with the Ensembl REST canonical
transcript, the Gramene model of the gene viewer and the stored model. Needs network access for NCBI efetch, Gramene and Ensembl.
Usage: python3 -I test_page_vs_ensembl.py"""
import gzip
import sys, json, subprocess, time, os, re, random, urllib.request
from playwright.sync_api import sync_playwright
HERE=__file__.rsplit('/',1)[0]
d=json.load(gzip.open(HERE+'/sample_models_866.json.gz','rt'));en=d['en']
changed=[g for g,e in en.items() if e.get('canonical_transcript') and not e['canonical_transcript'].rstrip('.').endswith('.1')]
def counts(exons,strand,cs,ce):
    n=len(exons);c={'exons':n,'introns':n-1,'u5':0,'cds':0,'u3':0}
    if cs is None: return c
    for a,b in exons:
        low=a<=min(b,cs-1); mid=max(a,cs)<=min(b,ce); hi=max(a,ce+1)<=b
        if strand>0: c['u5']+=low;c['u3']+=hi
        else: c['u3']+=low;c['u5']+=hi
        c['cds']+=mid
    return c
def ens_counts(e):
    ts=e['Transcript'];can=(e.get('canonical_transcript') or '').rstrip('.')
    t=next((x for x in ts if x['id']==can),None) or ts[0]
    ex=sorted([(x['start'],x['end']) for x in t['Exon']]);tr=t.get('Translation')
    return counts(ex,e['strand'],tr['start'] if tr else None,tr['end'] if tr else None),t['id']
random.seed(7)
cand=[g for g in changed if g in en and en[g].get('Transcript') and any(x.get('Translation') for x in en[g]['Transcript'])]
fwd=[g for g in cand if en[g]['strand']>0];rev=[g for g in cand if en[g]['strand']<0]
others=[g for g,e in en.items() if g not in set(changed) and len(e.get('Transcript',[]))>1 and any(x.get('Translation') for x in e['Transcript'])]
pick=random.sample(fwd,min(14,len(fwd)))+random.sample(rev,min(14,len(rev)))+random.sample(others,8)
print('picked',len(pick),flush=True)
root, port = '/home/claude/wheatnhr-atlas/web', '8766'
srv = subprocess.Popen(['python3','-m','http.server',port,'--bind','127.0.0.1'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(2); errs=[]; cache={}
def handle(route):
    u=route.request.url
    if u.startswith('http://127.0.0.1'): return route.continue_()
    try:
        if u in cache: body,ct=cache[u]
        else:
            rq=urllib.request.Request(u,headers={'User-Agent':'wheatbase-test'})
            with urllib.request.urlopen(rq,timeout=60) as r: body=r.read();ct=r.headers.get('content-type','text/plain')
            cache[u]=(body,ct)
        route.fulfill(status=200,body=body,headers={'content-type':ct,'access-control-allow-origin':'*'})
    except Exception as e: route.fulfill(status=502,body=str(e))
rows=[]
try:
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--js-flags=--max-old-space-size=4096']); pg=b.new_page()
        pg.route('**/*',handle)
        pg.on('pageerror',lambda e:errs.append('pageerror: '+str(e)[:300]))
        pg.goto(f"http://127.0.0.1:{port}/index.html",timeout=240000)
        pg.wait_for_function("()=>typeof st!=='undefined'&&Object.keys(st.reports).length>150000",timeout=600000)
        pg.wait_for_timeout(3000)
        pg.evaluate("()=>{location.hash='#tools';tTab('seqkit');}")
        for gid in pick:
            ec,etid=ens_counts(en[gid])
            try:
                r=pg.evaluate("""async(gid)=>{const m=await gvModel(gid);const g=await gvGenomic(m,300);
                  const gv=gpCounts(m.tr,'');
                  document.querySelector('#tqSeq').value='>'+gid+' genomic\\n'+g.sq;await runSeqKit();
                  const p=document.querySelector('#gpBox p.small');const txt=p?p.innerText:'';
                  const mm=txt.match(/transcript (\\S+) .*?(\\d+) exons?, (\\d+) introns? · 5′ UTR in (\\d+), CDS in (\\d+), 3′ UTR in (\\d+)/);
                  const st=await gpStored(gid);const sc=gpCounts(st.tr,'');
                  return {gram:gv,gramTid:m.tr.id,stored:sc,storedTid:st.tr.id,page:mm?{tid:mm[1],exons:+mm[2],introns:+mm[3],u5:+mm[4],cds:+mm[5],u3:+mm[6]}:null,svg:!!document.querySelector('#gpFig svg'),note:(document.querySelector('#gpBox .muted')||{}).innerText}}""",gid)
            except Exception as e:
                rows.append((gid,'ERR',str(e)[:150]));continue
            key=lambda c:(c['exons'],c['introns'],c['u5'],c['cds'],c['u3'])
            ok_g=key(r['gram'])==key(ec); ok_s=key(r['stored'])==key(ec); ok_p=bool(r['page']) and key(r['page'])==key(ec)
            tid_ok=(r['storedTid']==etid==r['gramTid']==(r['page'] or {}).get('tid'))
            rows.append((gid,en[gid]['strand'],etid,key(ec),'gramene' if ok_g else 'GRAMENE-DIFF','stored' if ok_s else 'STORED-DIFF','page' if ok_p else 'PAGE-DIFF','tid' if tid_ok else 'TID-DIFF:'+str((r['storedTid'],etid,r['gramTid'],(r['page'] or {}).get('tid'))),r['svg']))
        b.close()
finally:
    srv.terminate()
bad=0
for r in rows:
    print(r)
    if 'DIFF' in str(r) or 'ERR' in str(r): bad+=1
print('rows',len(rows),'with a difference',bad,'page errors',errs[:5])
