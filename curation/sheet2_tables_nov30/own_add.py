import json,re
W='/home/claude/wheatnhr-atlas/web/seed_ad98.json'
d=json.load(open(W));R=d['reports']
nid=max(int(r['id'][3:]) for r in R if r['id'].startswith('SH-'))
def new(**k):
    global nid;nid+=1
    r={'id':f'SH-{nid:04d}','cls':'MTA','start':None,'end':None,'asm':{},'curation':'hand (paper full text, 30 Nov 2026)','grade':'A','pve':'','stat':'','evidence':''};r.update(k);R.append(r);return r
def mid(r): return r['peak'] if r.get('peak') is not None else ((r['start']+r['end'])/2 if r.get('start') is not None else None)
# Kaur missing MTAs
K=open('kaur.txt').read();KP={}
for m in re.finditer(r'^\s*(\S+?)\s*\$?\s+([1-7][ABD])\s+([\d.]+)\s+([\d,]{6,})\s+([−\-]?[\d.]+)\s+([\d.]+)\s+([\d.]+)',K,re.M):
    KP.setdefault((m.group(1).rstrip('$'),m.group(2)),(int(m.group(4).replace(',',''))/1e6,float(m.group(6)),m.group(3)))
KR=[r for r in R if r['source']=='SH_kaurrvasisthankravatvkmi']
txt=' '.join(r['name']+' '+r.get('marker','')+' '+(r.get('note') or '') for r in KR)
for (mk,ch),(mb,p,cm) in KP.items():
    if mk in txt: continue
    near=[r for r in KR if r['chr']==ch and mid(r) is not None and abs(mid(r)-mb)<1.0]
    if near:
        t=near[0];t['marker']=(t.get('marker') or '')+(', ' if t.get('marker') else '')+mk
        t['note']=(t.get('note') or '')+f' Same locus as {mk} ({mb:.2f} Mb, Kaur et al. 2023 Table 3).';print('merged',mk,'->',t['name'])
    else:
        r=new(name=mk,disease='Powdery mildew',chr=ch,peak=round(mb,4),ref='RefSeq v1.0',marker=mk,stat=f'p {p:g}' if p>0 else 'p <0.0001',source='SH_kaurrvasisthankravatvkmi',
              evidence=f'Table 3: {mk} {ch} {cm} cM {mb*1e6:,.0f} bp p {p}',note=f'Kaur et al. (2023) WAMI panel GWAS, powdery mildew; physical position from Table 3 (IWGSC v1), read from the paper 30 Nov 2026.')
        KR.append(r);print('new',r['id'],mk,ch,mb)
# Sheikh 2025 Tables 2-3
S=open('sheikh.txt').read();n=0
for m in re.finditer(r'^\s*\d+\.\s+(E[\d, &CE]+?)\s{2,}(QTN_PM_EU\d+)\s+([ACGT]/[ACGT])\s+([1-7][ABD])\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(TRUE|FALSE)\s+(TRUE|FALSE)\s+([\d.]+)\s+([−\-]?\s?[\d.]+)',S,re.M):
    env,q,al,ch,mb,lod,lp,fdr,bon,r2,eff=m.groups();mb=float(mb);note=''
    if q=='QTN_PM_EU2518': mb=684.722417;note=' Table 2 prints 674.72 Mb; Tables 3 and 4 give 684,722,417 bp / 684.72 Mb, used here.'
    new(name=q,cls='QTN',disease='Powdery mildew',chr=ch,peak=round(mb,4),ref='RefSeq v2.1',marker=q,pve=r2,stat=f'LOD {lod}; -log10p {lp}',source='SH_sheikhiahmedskumarjtyagi',
        evidence=f'Table 2: {q} {al} {ch} {m.group(5)} Mb LOD {lod} -log10(P) {lp} r2 {r2}% effect {eff.replace(" ","")}; data sets {env.strip()}',
        note=f'Sheikh et al. (2025) wheat–Aegilops derivative panel, ML-GWAS (FASTmrMLM, pLARmEB), field powdery mildew; QTN common to data sets {env.strip()}; positions IWGSC RefSeq v2.1.{note}');n+=1
new(name='QTN_PM_EU2255',cls='QTN',disease='Powdery mildew',chr='2A',peak=773.1098,ref='RefSeq v2.1',marker='QTN_PM_EU2255',source='SH_sheikhiahmedskumarjtyagi',
    evidence='Table 3: QTN_PM_EU2255 2A 773,109,787 bp, near a reported QTL at 772,967,309-772,967,422 bp',note='Sheikh et al. (2025); listed in Table 3 (QTN near a known QTL); positions IWGSC RefSeq v2.1.');n+=1
print('Sheikh',n)
json.dump(d,open(W,'w'),ensure_ascii=False,separators=(',',':'))
