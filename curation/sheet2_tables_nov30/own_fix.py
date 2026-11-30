import json,re
W='/home/claude/wheatnhr-atlas/web/seed_ad98.json'
d=json.load(open(W));R=d['reports'];byid={r['id']:r for r in R}
def recs(src): return [r for r in R if r['source']==src]
log=[]
def setpk(r,mb,asm,how):
    r['start']=r['end']=None;r['peak']=round(mb,4);r['ref']=asm;r['asm']={};r['grade']='A'
    r['note']=re.sub(r'\s{2,}',' ',(r.get('note') or '')+f' Physical position {mb:g} Mb ({asm}) read from {how} of the paper (30 Nov 2026).')
# ---- Bhadana 2024 Table 3 ----
B=open('bhadana.txt').read()
for m in re.finditer(r'(SNP_\d+)\s*(?:\(([ACGT]/[ACGT])\))?\s+([1-7][ABD])\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)[–-]([\d.]+)',B):
    snp,al,ch,cm,mb,p1,p2=m.groups()
    for r in recs('SH_bhadanadkaurpkaurrravatv'):
        if r['name']==snp and r['chr']==ch:
            setpk(r,float(mb),'RefSeq v1.0','Table 3 (assembly not stated in the paper; DArTseq SNP positions)')
            r['stat']=f'-log10p {p1}–{p2}';log.append(('Bhadana',snp,ch,mb))
# SNP_100049992 allele on next line
# ---- Kaur 2023 Table 3: fill missing positions ----
K=open('kaur.txt').read();KP={}
for m in re.finditer(r'^\s*(\S+?)\s*\$?\s+([1-7][ABD])\s+([\d.]+)\s+([\d,]{6,})\s+([−\-]?[\d.]+)\s+([\d.]+)\s+([\d.]+)',K,re.M):
    mk,ch,cm,bp,eff,p,maf=m.groups();KP.setdefault((mk.rstrip('$').strip(),ch),[]).append((int(bp.replace(',','')),float(p)))
for r in recs('SH_kaurrvasisthankravatvkmi'):
    v=KP.get((r['name'],r['chr']))
    if not v: continue
    pmin=min(x[1] for x in v)
    if not r.get('stat'): r['stat']=f'p {pmin:g}' if pmin>0 else 'p <0.0001'
    if r.get('peak') is None and r.get('start') is None:
        setpk(r,v[0][0]/1e6,'RefSeq v1.0','Table 3 (IWGSC v1)');log.append(('Kaur',r['name'],r['chr'],v[0][0]))
# ---- Vasistha 2026 Table 3: p and allele effect ----
V=open('vasistha.txt').read()
for m in re.finditer(r'^\s*(\d{6,8})\s+([1-7][ABD])\s+([ACGT]/[ACGT])\s+(\d+)\s+([\d,]+)\s+(\d+)\w?\s+([−\-]?[\d.]+)\s+([\d.]+) × 10 ?[−\-](\d+)\s+([\d.]+)\s+([−\-]?[\d.]+)',V,re.M):
    snp,ch,al,cm,bp,nmod,meff,pm,pe,pmax,ae=m.groups()
    for r in recs('SH_vasisthankacharyabsravat'):
        if r['name']==snp:
            r['stat']=f'p {pm}e-{pe}';r['note']=re.sub(r'\s{2,}',' ',(r.get('note') or '')+f' Table 3: allele {al}, {cm} cM, {nmod} of 10 GWAS models, min p {pm}×10^-{pe}, allele effect {ae.replace("−","-")}% (RefSeq v1.0).')
            log.append(('Vasistha',snp,ch,'stat'))
json.dump(d,open(W,'w'),ensure_ascii=False,separators=(',',':'))
print(len(log));[print(x) for x in log]
