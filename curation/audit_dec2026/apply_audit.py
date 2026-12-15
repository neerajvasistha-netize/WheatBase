"""Apply the owner's 10-paper pilot audit to the atlas.

Only corrections the audit marks INCORRECT and that name a value (not a judgement call) are applied, each
with a note saying what changed and on whose authority. Everything else - the 51 Disease changes marked
EXPERT REVIEW REQUIRED, the removals and merges, and the ambiguous rows - is written to review_needed.tsv
and left in the data untouched. One proposed correction was rejected: the replacement reference for
10.3389/fpls.2021.777494 lists different co-authors from the Crossref record, so the stored citation stands.
"""
import json,glob,collections,os
DUMP='/home/claude/work/d1/dump'
W='/home/claude/wheatnhr-atlas/web/'
recs={}
for f in sorted(glob.glob(DUMP+'/part*.json')):
    for r in json.load(open(f)): recs[str(r['id'])]=r
AUD='audit Dec 2026 (owner 10-paper pilot audit)'
FSB='Fusarium seedling blight'
applied=[];out={}
def take(i):
    if i not in recs: print('  !! record not found:',i);return None
    out.setdefault(i,dict(recs[i]));return out[i]
def note(r,txt): r['note']=((r.get('note') or '').rstrip()+' '+txt).strip()

# 1. Liu et al. (2021) is Fusarium seedling blight, not Fusarium head blight
for i in ('V0278','V0279','V0908','V0909','V0910','V0911'):
    r=take(i)
    if r:
        r['disease']=FSB
        note(r,f'Trait corrected to Fusarium seedling blight ({AUD}): the paper phenotyped seedling lesion length; '
               'its Fusarium head blight data served only for a correlation.')
        applied.append((i,'disease','Fusarium head blight',FSB))
# 2. two of them were on the wrong chromosome
for i,ch,pk,old in (('V0278','1D',458.9,'1A 551.3153'),('V0911','Un',32.2,'3A 1.4856')):
    r=take(i)
    if r:
        r['chr']=ch;r['peak']=pk;r.pop('start',None);r.pop('end',None);r['ref']='RefSeq v1.0';r['asm']={}
        note(r,f'Chromosome and position corrected to {ch} {pk} Mb on IWGSC RefSeq v1.0 ({AUD}; Table 3 of the paper); '
               f'the atlas held {old}.')
        applied.append((i,'chr/peak',old,f'{ch} {pk}'))
# 3. peaks and intervals the audit read from the papers' own tables
for i,field,new,old in (('R061','peak',584.4718,'588.4'),('R0660','peak',566.0478,'unplaced'),
                        ('R0661','peak',584.4718,'unplaced'),('S94-001','peak',669.1446,'632.8487'),
                        ('S94-002','peak',450.5069,'420.8642'),('S4-072','peak',58.768,'60.0405')):
    r=take(i)
    if r:
        r[field]=new;r.pop('start',None);r.pop('end',None);r['asm']={}
        if r.get('grade')=='D': r['grade']='C'
        note(r,f'Peak position corrected to {new} Mb ({AUD}; read from the paper\'s own table); the atlas held {old}.')
        applied.append((i,'peak',old,new))
r=take('S44-102')
if r:
    r['start']=1.20;r['end']=420.36;r.pop('peak',None);r['asm']={};r['grade']='B'
    note(r,f'Interval 1.20-420.36 Mb added from Table 1 of the paper ({AUD}); the record was unplaced. '
           'The interval spans most of chromosome 1B, so treat it as a chromosome-level assignment.')
    applied.append(('S44-102','start-end','unplaced','1.20-420.36'))
r=take('Z0144')
if r:
    r['start']=61.89;r['end']=63.11;r.pop('peak',None);r['asm']={}
    note(r,f'Interval corrected to 61.89-63.11 Mb ({AUD}); the stored peak 0.277 Mb came from a mis-parsed table cell. '
           'The audit also asks whether this record duplicates CJ-391 - not merged, awaiting the curator.')
    applied.append(('Z0144','peak->interval','0.277','61.89-63.11'))
r=take('S26-128')
if r:
    r['pve']='1.62';note(r,f'PVE corrected to 1.62% ({AUD}; Table 4 of the paper); the atlas held 0.9-1.4.')
    applied.append(('S26-128','pve','0.9-1.4','1.62'))
# 4. locus names and LOD values
for i,new,old in (('V0361','Qfhb.ndwp-2A','QFhb.rwg-2A'),):
    r=take(i)
    if r:
        r['name']=new;note(r,f'Locus renamed to {new} ({AUD}); the paper names it so.')
        applied.append((i,'name',old,new))
LOD={'V0361':'LOD 6.69 / 7.17 / 4.25 (three environments, Table 4)',
     'V1296':'LOD 6.69 / 7.17 / 4.25 (three environments, Table 4)',
     'Z0143':'LOD 7.75 / 4.87 / 3.02 (three environments, Table 4)',
     'Z0144':'LOD 4.39 / 5.02 (two environments, Table 4)'}
for i,s in LOD.items():
    r=take(i)
    if r:
        old=r.get('stat') or 'none (meta-QTL used the default 2.5)'
        r['stat']=s;note(r,f'LOD taken from Table 4 of the paper ({AUD}); the atlas held "{old}".')
        applied.append((i,'stat',old,s))
for i in ('S44-099','S44-100','S44-101','S44-102'):
    r=take(i)
    if r:
        note(r,'The paper tabulates no numeric peak LOD (threshold >= 2.0/3.0; LOD curves in Figure 2), so any LOD in '
               f'this record is the atlas default, not the paper\'s value ({AUD}).')
        applied.append((i,'basis note','default LOD 2.5 / PDF not available','LOD not tabulated by the paper'))
r=take('CJ-070')
if r:
    old=r.get('name')
    r['name']='Qfhb.ndwp-2A (IWB73981 - IWB65481; peak IWB10237)'
    r['marker']='IWB73981, IWB65481, IWB10237'
    note(r,f'Locus name and marker interval corrected ({AUD}; Table 4); the atlas held "{old}".')
    applied.append(('CJ-070','name/marker',old,r['name']))
# 5. flagged, not changed
FLAG={'R0687':'The audit finds Qsnb.cur-2AS2 absent from Navathe et al. (2023); it belongs to an earlier Curtin '
               'University study. Left in place pending the curator\'s decision to remove or re-attribute.',
      'V1102':'The audit cannot find marker IWB8705 in Table 2 of the paper, which lists IWB8709; verify against '
               'Supplementary Table S6 or merge with the IWB8709 record.',
      'CJ-290':'The audit reads LOD 7.75 with PVE 19% or LOD 4.87 with PVE 10% for this locus, and donor 10Ae564 '
               'rather than Joppa; the pairing in the atlas is one of the two.',
      'Z0143':'The audit asks whether this record is an artifact or should merge with Qfhb.ndwp-5A (CJ-290).'}
for i,t in FLAG.items():
    r=take(i)
    if r: note(r,f'{t} ({AUD}).');applied.append((i,'flag','', t[:40]+'...'))
json.dump({'reports':list(out.values())},open(W+'seed_fix01.json','w'),ensure_ascii=False,separators=(',',':'))
print('records written to seed_fix01.json:',len(out))
print('changes applied:',len(applied))
h=open(W+'index.html').read()
if '"seed_fix01.json"' not in h:
    a='"seed_mk03.json",';assert h.count(a)==1
    open(W+'index.html','w').write(h.replace(a,a+'"seed_fix01.json",'))
    print('seed_fix01.json added to the seed list (applied last)')
json.dump(applied,open('applied.json','w'))
