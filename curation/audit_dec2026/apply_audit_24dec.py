"""Audit 24 Dec 2026: apply the corrections of WheatBase_Flagged_Audit.xlsx (first workbook) and, where it could be checked
against the paper, the extra corrections of WheatBase_Flagged_Records_Audited_Corrected.xlsx (second workbook).

Applied (see README.md in this folder for the reasoning and for what was held):
  A  32 records : 16 trait fragments recovered (name/trait class), 2 markers restored, 9 flanking-marker intervals restored,
                  5 gene names restored
  B   5 GM_Abdollahi2022 records : marker position replaced by the closest marker of the QTL's own row of Table 3 (build to verify)
      2 AB_Pu2026 records       : assembly label CS-IAAS (interval kept, no conversion)
      2 SX_001 records          : assembly label RefSeq v2.0 (bp values kept)
     68 AB_Rustamova2026b records: assembly label RefSeq v2.1 (the paper uses IWGSC RefSeq v2.1; values unchanged)
      1 SX_044 record (SX-01072) : interval 660.551164-694.722974 Mb as printed in the paper's text (the supplementary sheet held
                                   the same interval widened by 10 Mb on each side)
  C   9 AB_Schierenbeck2023 records: the negative value is the R2 column, kept in the note; PVE left blank; additive effect stored
Nothing else is changed. Run from the repo root:  python3 -I curation/audit_dec2026/apply_audit_24dec.py [--dry]
"""
import json,os,sys,re,csv,collections
HERE=os.path.dirname(os.path.abspath(__file__));W=os.path.join(HERE,'..','..','web')+'/'
sys.path.insert(0,os.path.join(HERE,'..','pangenome_anchors_dec2026'))
import relift as R
DRY='--dry' in sys.argv
TAG="Audit, 24 Dec 2026: "
A=json.load(open(os.path.join(HERE,'audit_24dec_A_decisions.json'),encoding='utf-8'))
X=json.load(open(os.path.join(HERE,'audit_24dec_second_workbook_ids.json'),encoding='utf-8'))
raw_html=open(W+'index.html',encoding='utf-8').read()
i=raw_html.find('["seed_cgsw.json"');j=raw_html.find(']',i)
ORDER=['seed_base.json']+json.loads(raw_html[i:j+1])
log=[];stat=collections.Counter()

def add_note(r,text,cur):
    r['note']=((r.get('note') or '')+' '+TAG+text).strip()
    if cur:r['curation']=((r.get('curation') or '')+' | '+cur).strip(' |')
def coords(r):
    iv=r.get('start') is not None
    s=r['start'] if iv else r['peak'];e=(r.get('end') if r.get('end') is not None else s) if iv else s
    return iv,min(s,e),max(s,e)
def rebuild_asm(r):
    """asm entries for RefSeq v1.0 / v2.1 from the record's own coordinates and label, then the 13 cultivars (relift.fix)."""
    ch=r['chr'];iv,s,e=coords(r);ref=r['ref'];a={}
    def put(res,flag):
        o={'chr':res.get('chr',ch),'flag':flag if res.get('flag')=='ok' else res['flag']}
        if 'start' in res:o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
        return o
    own=({'chr':ch,'start':s,'end':e} if iv else {'chr':ch,'peak':s})
    if ref=='RefSeq v1.0':
        a['RefSeq v1.0']={'chr':ch,'flag':'as_reported',**{k:v for k,v in own.items() if k!='chr'}}
        a['RefSeq v2.1']=put(R.L.lift(ch,s,e,R.anc,R.v21),'converted from RefSeq v1.0')
    elif ref in('RefSeq v2.1','RefSeq v2.0'):
        a['RefSeq v2.1']={'chr':ch,'flag':'as_reported' if ref=='RefSeq v2.1' else 'v2.0_as_reported',**{k:v for k,v in own.items() if k!='chr'}}
        a['RefSeq v1.0']=put(R.L.lift(ch,s,e,R.rev,R.ref),'converted from '+ref)
    r['asm']=a
    R.fix(r)

CLASS={'Flour protein':'Flour protein content','Cookie top grade':'Cookie top grade','Yellow index':'Yellow index',
       'Yellow pigment content / Yellow index':'Yellow pigment content'}
def cls_of(t):return CLASS.get(t,t)

EDITS={}
def reg(i,fn):EDITS.setdefault(i,[]).append(fn)

# ---- A -------------------------------------------------------------------------------------------------------------------------
for rid,d in A.items():
    def fn(r,d=d):
        old=(r.get('name'),r.get('disease'));k=d['decision']
        if k=='Recover phenotype':
            cl=cls_of(d['trait']);r['disease']=cl;r['name']=f"{cl} locus {d['chr']}";r['marker']='';r['trait']=d['trait']
            if d['cM'] is not None:
                pos=f"Table 5 lists this trait on {d['chr']} at {d['cM']:g} cM ({d['Mb']:g} Mb); the table gives no marker or SNP identifier, so no position is assigned to this record."
            else:
                pos=f"Table 5 lists several positions for this trait on {d['chr']} and the record cannot be matched to one of them; no position is assigned."
            add_note(r,f"the name '{d['prior_name']}' was a fragment of the trait name and was removed; the trait supported by the source is {d['trait']}. "+pos,"name and trait class recovered, Dec 2026 (audit)")
        elif k=='Restore marker':
            r['name']=d['name'];r['marker']=d['name'];r['disease']=cls_of(d['trait'])
            add_note(r,f"'{d['prior_name']}' belongs to the literature column of the table, not to the locus; the marker is {d['name']} ({d['evidence']}). Trait class changed from {d['prior_class']} to {cls_of(d['trait'])}.","name and trait class restored, Dec 2026 (audit)")
        elif k=='Restore interval':
            r['name']=d['name'];r['marker']=d['name'];r['disease']=cls_of(d['trait']);r['trait']=d['trait']
            add_note(r,f"the flanking markers of the published interval ({d['name']}) replace the first token '{d['prior_name']}'; the interval is not a named QTL. Trait: {d['trait']}.","interval restored, Dec 2026 (audit)")
        elif k=='Restore gene':
            r['name']=d['name'];r['disease']=cls_of(d['trait'])
            add_note(r,f"the gene name {d['name']} replaces the placeholder 'gene'. Reported in a review table (secondary compilation): check the primary study before counting it as independent evidence.","gene name restored, Dec 2026 (audit)")
        stat[k]+=1;log.append([r['id'],'A',k,'name/class',f"{old[0]} / {old[1]}",f"{r['name']} / {r['disease']}"])
    reg(rid,fn)

# ---- B: GM_Abdollahi2022 (closest marker of the QTL's own row, Table 3; verified against the paper for all five QTL names)
GM={'GM-00794':('7A',83.776793,'chr7A_83776793'),'GM-00802':('4D',120.094414,'chr4D_120094414'),'GM-00809':('5A',589.287461,'chr5A_589287461'),
    'GM-00832':('1A',11.934211,'chr1A_11934211'),'GM-00844':('1D',34.011022,'chr1D_34011022')}
for rid,(ch,mb,mk) in GM.items():
    def fn(r,ch=ch,mb=mb,mk=mk):
        assert r['chr']==ch,r['id']
        old=(r['peak'],r['marker']);r['peak']=mb;r['marker']=mk;r['grade']='B';rebuild_asm(r)
        add_note(r,f"the position {old[0]:g} Mb came from a marker of another QTL row (the chromosome of the QTL name was prefixed to a marker number read from a different row). It is replaced by the closest marker of this QTL in Table 3 ({mk}, {mb:g} Mb). Stored as a marker position, not a verified QTL peak; the assembly of the GBS marker coordinates is to be verified. The LOD and PVE stored with this record were not matched to this QTL's row of Table 3 and are under review.","marker position corrected from Table 3, build to verify (audit 24 Dec 2026)")
        stat['GM marker position']+=1;log.append([r['id'],'B','Correct marker position','peak',old[0],mb])
    reg(rid,fn)
# ---- B: CS-IAAS and RefSeq v2.0
for rid in('AB-00634','AB-00719'):
    def fn(r):
        old=r['ref'];r['ref']='CS-IAAS';r['asm']={'_note':'Positions are on the CS-IAAS assembly (Table S3 of the source). They are published values and have not been converted to RefSeq or to the pangenome assemblies.'}
        add_note(r,"Table S3 states that the positions are on the CS-IAAS assembly, not RefSeq v2.1; the published interval is kept and the earlier approximate use as RefSeq v2.1 (with derived positions on the other assemblies) is removed.","assembly corrected to CS-IAAS (audit 24 Dec 2026)")
        stat['CS-IAAS']+=1;log.append([r['id'],'B','Correct assembly','ref',old,'CS-IAAS'])
    reg(rid,fn)
for rid in('SX-04904','SX-04992'):
    def fn(r):
        old=r['ref'];r['ref']='RefSeq v2.0';rebuild_asm(r)
        add_note(r,"the original map of the source is RefSeq v2.0; the published bp values are kept unchanged and the assembly label is corrected from RefSeq v2.1.","assembly corrected to RefSeq v2.0 (audit 24 Dec 2026)")
        stat['v2.0']+=1;log.append([r['id'],'B','Correct assembly','ref',old,'RefSeq v2.0'])
    reg(rid,fn)
# ---- B: Rustamova 2026b
for rid in X['rustamova_relabel_ids']:
    def fn(r):
        old=r['ref'];r['ref']='RefSeq v2.1';rebuild_asm(r)
        add_note(r,"the source (Rustamova et al. 2026) anchors its markers to IWGSC RefSeq v2.1 and this position lies beyond the end of the chromosome in RefSeq v1.0; the assembly label is corrected from RefSeq v1.0 to RefSeq v2.1. The position values are unchanged.","assembly corrected to RefSeq v2.1 (audit 24 Dec 2026)")
        stat['Rustamova v2.1']+=1;log.append([r['id'],'B','Relabel RefSeq v1.0 to v2.1','ref',old,'RefSeq v2.1'])
    reg(rid,fn)
# ---- B: SX-01072
def sx01072(r):
    assert r['ref']=='RefSeq v2.1' and abs(r['start']-650.55)<1e-9
    old=(r['start'],r['end']);r['start']=660.551164;r['end']=694.722974;rebuild_asm(r)
    add_note(r,"the paper gives QHld.msu-1B as 1B: 660,551,164 to 694,722,974 bp (IWGSC RefSeq v2.1). The 650.55 to 704.72 Mb taken from supplementary sheet S9 is this interval widened by 10 Mb on each side, so the interval is corrected to the one printed in the paper.","interval corrected from the paper's text (audit 24 Dec 2026)")
    stat['SX-01072']+=1;log.append(['SX-01072','B','Correct interval','start,end',f"{old[0]}-{old[1]}",'660.551164-694.722974'])
reg('SX-01072',sx01072)
# ---- C: Schierenbeck negative R2
EFF={'AB-14479':0.053,'AB-14499':-0.049,'AB-14515':-0.047,'AB-14516':-0.04,'AB-14517':-0.029,'AB-14533':0.07,'AB-14535':0.095,'AB-14570':0.391,'AB-14620':0.238}
for rid,ef in EFF.items():
    def fn(r,ef=ef):
        old=r['pve'];assert str(old).startswith('-')
        r['pve']='';r['effect']=str(ef)
        add_note(r,f"the negative value {old} is the R2 column of Table S3 (a negative R2, not a proportion of variance explained). It is kept here as reported and PVE is left blank so that it does not enter PVE statistics. The additive effect ({ef:g}) is stored in the effect field.","negative R2 separated from PVE (audit 24 Dec 2026)")
        stat['R2 not PVE']+=1;log.append([r['id'],'C','Separate R2 from PVE','pve',old,''])
    reg(rid,fn)

# ---- run over the seed files ---------------------------------------------------------------------------------------------------
done=collections.Counter()
for f in ORDER:
    p=W+f
    if not os.path.exists(p):continue
    raw=open(p,encoding='utf-8').read()
    if not any(('"'+i+'"') in raw for i in EDITS):continue
    d=json.loads(raw);ch=0
    sep=(', ',': ') if ', ' in raw[:3000] else (',',':')
    assert json.dumps(d,ensure_ascii=False,separators=sep)==raw,('round-trip',f)
    for r in d['reports']:
        if r['id'] in EDITS:
            for fn in EDITS[r['id']]:fn(r)
            done[r['id']]+=1;ch+=1
    if ch:
        print(f,ch)
        if not DRY:open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=sep))
missing=[i for i in EDITS if not done[i]]
print('records edited:',len(done),'| edit calls',sum(len(v) for v in EDITS.values()),'| not found:',missing)
print(stat)
if not DRY:
    with open(os.path.join(HERE,'audit_24dec_applied.csv'),'w',newline='',encoding='utf-8') as g:
        w=csv.writer(g);w.writerow(['id','group','action','field','old','new']);w.writerows(log)
