# Headless test of the PCR primer design drop-down (Standard / KASP compatible / AS-PCR compatible / GEAR / Dual-GEAR).
# Usage: serve web/ on port 8767, then: python3 -I dropdown_test.py
import json, random, re
from playwright.sync_api import sync_playwright
random.seed(5)
def rnd(n): return "".join(random.choice("ACGT") for _ in range(n))
def rc(s): return s[::-1].translate(str.maketrans("ACGT","TGCA"))
EX="GATTGACAAAGTCACCACATGCACACATGCACCTCAGTCAACAGGTACGT[A/G]ATCTACAGCTGGACAAATAGCCTACCCATGTCAAGCTCTGCCGGGTGGAC"
FAM="GAAGGTGACCAAGTTCATGCT"; HEX="GAAGGTCGGAGTCAACGGATT"
out={}; errs=[]
# asTools() is closure-scoped on the page, so take the real open_tool execute function out of index.html and run it in the page
_t=open("web/index.html",encoding="utf-8").read(); _a=_t.index("execute:i=>{const P={major_genes"); _b=_t.index("return {opened:i.tool};}}];}",_a)
OPEN_TOOL_SRC=_t[_a+len("execute:"):_b+len("return {opened:i.tool};}")]
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={"width":1300,"height":1000})
    pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.on("console", lambda m: errs.append("console:"+m.text[:200]) if m.type=="error" and "Failed to load resource" not in m.text else None)
    pg.goto("http://127.0.0.1:8767/index.html", wait_until="load", timeout=120000); pg.wait_for_timeout(8000)
    E=lambda js,*a: pg.evaluate(js,*a) if a else pg.evaluate(js)
    E("()=>{location.hash='#genomic'}"); pg.wait_for_timeout(1500)
    E("()=>{window.__toolsGo?null:toolsHook(); tTab('pcr')}"); pg.wait_for_timeout(500)
    out["tail_boxes_prefilled"]=E("()=>[document.getElementById('grTail').value===GEAR_TAIL_DEFAULT,document.getElementById('dgTail').value===GEAR_TAIL_DEFAULT,GEAR_TAIL_DEFAULT.length]")
    out["no_placeholder_tokens"]=("@@GEAR_TAIL@@" not in _t and "@@BLASTNOTE@@" not in _t)
    out["tail_note_text"]=E("()=>['grTailNote','dgTailNote'].map(i=>{const t=document.getElementById(i).textContent;return [/BLASTN 2\\.18\\.0\\+/.test(t),/22 nucleotides in wheat and 23 nucleotides in green plants/.test(t),/not been tested on a gel/.test(t)]})")
    # 1 menu and drop-down
    out["menu_items"]=E("()=>TG.G.genomic.items.map(i=>i[0]).filter(x=>/primer|CAPS/i.test(x))")
    out["menu_buttons"]=E("()=>[...document.querySelectorAll('button,a,li,div')].filter(e=>e.children.length===0&&/primer design|CAPS enzyme/.test(e.textContent)).map(e=>e.textContent.trim()).slice(0,12)")
    out["options"]=E("()=>[...document.querySelectorAll('#ppMode option')].map(o=>o.value+'='+o.textContent)")
    out["labels_ok"]=E("()=>JSON.stringify([...document.querySelectorAll('#ppMode option')].map(o=>o.value+'='+o.textContent))")==json.dumps(["std=Standard","kasp=Kompetitive Allele-Specific PCR (KASP) compatible","asp=Allele-Specific PCR (AS-PCR) compatible","gear=Gel-based Endpoint Allele Recognition (GEAR)","dgear=Dual Gel-based Endpoint Allele Recognition (Dual-GEAR)"],separators=(",",":"))
    out["button_labels"]=E("()=>['tpGo','tkGo','apGo','grGo','dgGo'].map(i=>document.getElementById(i).textContent)")
    out["legacy_tabs"]=E("()=>[...document.querySelectorAll('.ttab')].map(b=>b.textContent).filter(t=>/primer|CAPS/.test(t))")
    out["no_old_panes"]=E("()=>!document.getElementById('tp-asp')&&!document.getElementById('tp-kasp')")
    vis=lambda: E("()=>['ppStd','ppAsp','ppKasp','ppGear','ppDual'].map(id=>{const e=document.getElementById(id);return e&&e.style.display!=='none'?1:0}).join('')+'|'+(document.getElementById('tp-pcr').style.display!=='none'?'pane':'hidden')")
    out["default_mode"]=[E("()=>document.getElementById('ppMode').value"),vis()]
    # 2 switching by the drop-down itself (value + change event)
    sw={}
    for m in ["asp","kasp","gear","dgear","std"]:
        E("(m)=>{const s=document.getElementById('ppMode');s.value=m;s.dispatchEvent(new Event('change'))}",m); sw[m]=vis()
    out["switch"]=sw
    ids=E("()=>[...document.querySelectorAll('[id]')].map(e=>e.id)"); out["duplicate_ids"]=sorted({i for i in ids if ids.count(i)>1})[:10]
    # 3 Standard design
    E("(s)=>{document.getElementById('tpSeq').value=s;document.getElementById('tpGo').click()}",rnd(600)); pg.wait_for_timeout(800)
    out["std_rows"]=E("()=>document.querySelectorAll('#tpOut table tbody tr').length"); out["std_head"]=E("()=>document.getElementById('tpOut').innerText.slice(0,150)")
    # 4 Allele-specific
    E("()=>{ppMode('asp');document.getElementById('apEx').click();document.getElementById('apGo').click()}"); pg.wait_for_timeout(600)
    out["asp_tables"]=E("()=>document.querySelectorAll('#apOut table').length"); out["asp_ok"]=E("()=>/SantaLucia 1998/.test(document.getElementById('apOut').innerText)")
    # 5 KASP: example + design, then an independent check on random flanks
    E("()=>{ppMode('kasp');document.getElementById('tkEx').click();document.getElementById('tkGo').click()}"); pg.wait_for_timeout(600)
    out["kasp_panels"]=E("()=>document.querySelectorAll('#tkOut .panel').length"); t=E("()=>document.getElementById('tkOut').innerText"); out["kasp_text"]=t[:260]
    out["kasp_tails_shown"]=FAM in E("()=>document.getElementById('tkOut').innerHTML") and HEX in E("()=>document.getElementById('tkOut').innerHTML")
    bad=[];n=0
    for pair in ["A/G","C/T","A/T","C/G","A/C","G/T"]:
        a1,a2=pair.split("/")
        for _ in range(4):
            up,dn=rnd(random.choice([60,90,150])),rnd(random.choice([90,150,250]))
            r=E("(s)=>designKASP(s,{tm:60})",up+"["+pair+"]"+dn)
            if "err" in r: continue
            for x in r["res"]:
                n+=1
                if x["orient"].startswith("forward"): U,Dn,A1,A2=up,dn,a1,a2
                else: U,Dn,A1,A2=rc(dn),rc(up),rc(a1),rc(a2)
                for pr,A in ((x["as"]["p1"],A1),(x["as"]["p2"],A2)):
                    if pr[-1]!=A or not U.endswith(pr[:-1]): bad.append(("3prime",pair,x["orient"]))
                if not (50<=x["cr"]["size"]<=130): bad.append(("size",pair,x["cr"]["size"]))
                amp=U[len(U)-(x["as"]["L"]-1):]+A1+Dn
                if rc(x["cr"]["p"])!=amp[x["cr"]["size"]-len(x["cr"]["p"]):x["cr"]["size"]]: bad.append(("common",pair))
    out["kasp_random_checked"]=n; out["kasp_failures"]=bad[:6]
    out["kasp_err"]=E("()=>designKASP('ACGT[A/G',{tm:60})")
    # 5b GEAR: design, tail handling, band sizes, protocol text, independent check on random flanks
    import re as _re0
    E("()=>{ppMode('gear');document.getElementById('grTail').value=GEAR_TAIL_DEFAULT}")
    dt=E("()=>({v:document.getElementById('grTail').value,c:typeof GEAR_TAIL_DEFAULT==='string'?GEAR_TAIL_DEFAULT:null})")
    DT=dt["c"] or ""
    out["gear_default_tail"]={"box_equals_const":dt["v"]==DT,"len":len(DT),"acgt_only":bool(_re0.fullmatch(r"[ACGT]{40}",DT)),"gc_percent":round(100*sum(c in "GC" for c in DT)/max(1,len(DT)),1)}
    E("()=>{document.getElementById('grTail').value=GEAR_TAIL_DEFAULT;document.getElementById('grAl').value='1';document.getElementById('grEx').click();document.getElementById('grGo').click()}"); pg.wait_for_timeout(500)
    gd=E("()=>document.getElementById('grOut').innerText").replace("\n"," ").replace("\t","").replace(" ","")
    rd=E("(s)=>designGEAR(s,{tm:60,tailed:1,tail:''})",EX)
    out["gear_default_tail_in_output"]=[(DT+rd["res"][0]["as"]["p1"]) in gd,"Tailsequencenotentered" not in gd]
    E("()=>{document.getElementById('grTail').value='';document.getElementById('grTailDef').click()}")
    out["gear_default_button_restores"]=E("()=>document.getElementById('grTail').value===GEAR_TAIL_DEFAULT")
    TAIL40=rnd(40)
    E("()=>{ppMode('gear');document.getElementById('grTail').value='';document.getElementById('grAl').value='1';document.getElementById('grEx').click();document.getElementById('grGo').click()}"); pg.wait_for_timeout(600)
    g=E("()=>document.getElementById('grOut').innerText")
    out["gear_panels"]=E("()=>document.querySelectorAll('#grOut .panel').length")
    out["gear_text_checks"]={k:(k in g) for k in ["(tailed)","[40-nt tail]","Tail sequence not entered","GEAR protocol","4% agarose in 1× Tris-borate-EDTA (TBE) buffer at 110 V for 240 min","1.95 µL 2× ReadyMix Taq","95 °C for 15 min","61.0 to 55.6 °C","30 cycles of 95 °C for 20 s and 55 °C for 60 s","4 and 1 of 110"]}
    r0=E("(s)=>designGEAR(s,{tm:60,tailed:1,tail:''})",EX); S=r0["res"][0]["cr"]["size"]
    out["gear_band_sizes_in_page"]=[f"{S} bp" in g, f"{S+40} bp" in g, f"{S} and {S+40} bp" in g]
    E("()=>{document.getElementById('grTail').value=%s;document.getElementById('grGo').click()}"%json.dumps(TAIL40.lower())); pg.wait_for_timeout(400)
    g=E("()=>document.getElementById('grOut').innerText").replace("\n"," ").replace("\t","")
    out["gear_tail_shown_uppercased"]=TAIL40 in g.replace(" ","") and "Tail sequence not entered" not in g
    tp=r0["res"][0]["as"]["p1"]; out["gear_tail_precedes_primer"]=(TAIL40+tp) in g.replace(" ","")
    E("()=>{document.getElementById('grAl').value='2';document.getElementById('grGo').click()}"); pg.wait_for_timeout(400)
    tp2=r0["res"][0]["as"]["p2"]; g2=E("()=>document.getElementById('grOut').innerText").replace("\n"," ").replace("\t","").replace(" ","")
    out["gear_tailed_allele_switch"]=[(TAIL40+tp2) in g2, (TAIL40+tp) in g2]
    E("()=>{document.getElementById('grAl').value='1';document.getElementById('grTail').value='ACGTX';document.getElementById('grGo').click()}"); pg.wait_for_timeout(300)
    out["gear_bad_tail"]=E("()=>document.getElementById('grOut').innerText")[:80]
    E("()=>{document.getElementById('grTail').value=%s;document.getElementById('grGo').click()}"%json.dumps(TAIL40[:30])); pg.wait_for_timeout(300)
    t30=E("()=>document.getElementById('grOut').innerText"); out["gear_30nt_note"]=("30 nt" in t30, f"{S+30} bp" in t30)
    bad=[];n=0
    for pair in ["A/G","C/T","A/T","C/G","A/C","G/T"]:
        a1,a2=pair.split("/")
        for k in (1,2):
            for _ in range(3):
                up,dn=rnd(random.choice([60,90,150])),rnd(random.choice([90,150,250]))
                r=E("([s,k,tl])=>designGEAR(s,{tm:60,tailed:k,tail:tl})",[up+"["+pair+"]"+dn,k,TAIL40])
                if "err" in r: continue
                for x in r["res"]:
                    n+=1
                    if x["orient"].startswith("forward"): U,Dn,A1,A2=up,dn,a1,a2
                    else: U,Dn,A1,A2=rc(dn),rc(up),rc(a1),rc(a2)
                    for pr,A in ((x["as"]["p1"],A1),(x["as"]["p2"],A2)):
                        if pr[-1]!=A or not U.endswith(pr[:-1]): bad.append(("3prime",pair,x["orient"]))
                    if x["tailed"]!=k: bad.append(("tailed",pair,k))
                    if not (50<=x["cr"]["size"]<=130): bad.append(("size",pair,x["cr"]["size"]))
                    amp=U[len(U)-(x["as"]["L"]-1):]+A1+Dn
                    if rc(x["cr"]["p"])!=amp[x["cr"]["size"]-len(x["cr"]["p"]):x["cr"]["size"]]: bad.append(("common",pair))
                if r["tail"]["len"]!=40 or r["tail"]["seq"]!=TAIL40: bad.append(("tail",pair))
    out["gear_random_checked"]=n; out["gear_failures"]=bad[:6]
    out["gear_err"]=E("()=>designGEAR('ACGT[A/G',{tm:60,tailed:1,tail:''})")
    out["gear_touchdown"]=E("()=>gearTouchdown()")
    # 5c Dual-GEAR: dye tail next to the gene-specific part, 40-nt tail 5' of the dye tail on the chosen primer, band sizes S+21 and S+61
    E("()=>{ppMode('dgear');document.getElementById('dgTail').value='';document.getElementById('dgTailDef').click();document.getElementById('dgAl').value='1';document.getElementById('dgEx').click();document.getElementById('dgGo').click()}"); pg.wait_for_timeout(500)
    dtxt=E("()=>document.getElementById('dgOut').innerText"); dn=dtxt.replace("\n"," ").replace("\t","").replace(" ","")
    rd2=E("(s)=>designGEAR(s,{tm:60,tailed:1,tail:GEAR_TAIL_DEFAULT})",EX); x0=rd2["res"][0]; S2=x0["cr"]["size"]; q1,q2=x0["as"]["p1"],x0["as"]["p2"]
    out["dual_default_box_after_button"]=E("()=>document.getElementById('dgTail').value===GEAR_TAIL_DEFAULT")
    out["dual_panels"]=E("()=>document.querySelectorAll('#dgOut .panel').length")
    out["dual_order_tail_dye_primer"]=[(DT+FAM+q1) in dn, (HEX+q2) in dn, (DT+HEX+q2) not in dn]
    out["dual_primer_lengths"]=[f"{len(q1)+21+40} nt" in dtxt, f"{len(q2)+21} nt" in dtxt]
    out["dual_band_sizes"]=[f"{S2+21} bp" in dtxt, f"{S2+21+40} bp" in dtxt, f"{S2+21} and {S2+21+40} bp" in dtxt]
    out["dual_fluorescence_column"]=["fluorescence" in dtxt.lower(), "FAM and HEX" in dtxt]
    out["dual_text_checks"]={k:(k in dtxt) for k in ["Dual-GEAR primers on the","Allele A forward (FAM, tailed)","Allele G forward (HEX)","Dual-GEAR is a combination of two methods, not a published protocol","Gel read-out: GEAR protocol","The paper has no fluorescence read-out","polyacrylamide gel electrophoresis (PAGE)","KASP system of LGC","The tail is the WheatBase default"]}
    E("()=>{document.getElementById('dgAl').value='2';document.getElementById('dgGo').click()}"); pg.wait_for_timeout(400)
    dn2=E("()=>document.getElementById('dgOut').innerText").replace("\n"," ").replace("\t","").replace(" ","")
    out["dual_tailed_allele_switch"]=[(DT+HEX+q2) in dn2, (DT+FAM+q1) in dn2, (FAM+q1) in dn2]
    E("()=>{document.getElementById('dgAl').value='1';document.getElementById('dgTail').value='ACGTX';document.getElementById('dgGo').click()}"); pg.wait_for_timeout(300)
    out["dual_bad_tail"]=E("()=>document.getElementById('dgOut').innerText")[:80]
    E("()=>{document.getElementById('dgTail').value='';document.getElementById('dgGo').click()}"); pg.wait_for_timeout(300)
    d3=E("()=>document.getElementById('dgOut').innerText"); out["dual_empty_tail"]=["[40-nt tail]" in d3,"Tail sequence not entered" in d3,f"{S2+21+40} bp" in d3]
    E("()=>{document.getElementById('dgTail').value=%s;document.getElementById('dgGo').click()}"%json.dumps(TAIL40[:30])); pg.wait_for_timeout(300)
    d4=E("()=>document.getElementById('dgOut').innerText"); out["dual_30nt_tail"]=["30 nt" in d4, f"{S2+21+30} bp" in d4]
    # GEAR (plain) must be unchanged by the shared code: no dye tail, no fluorescence column
    E("()=>{ppMode('gear');document.getElementById('grTail').value=GEAR_TAIL_DEFAULT;document.getElementById('grEx').click();document.getElementById('grGo').click()}"); pg.wait_for_timeout(400)
    gtx=E("()=>document.getElementById('grOut').innerText"); gn=gtx.replace("\n"," ").replace("\t","").replace(" ","")
    out["gear_plain_unchanged"]=[(DT+q1) in gn, (FAM) not in gn, "fluorescence" not in gtx.lower(), f"{S2} bp" in gtx, f"{S2+40} bp" in gtx, "Dual-GEAR" not in gtx]
    # random flanks: the Dual-GEAR primers are the same gene-specific primers as GEAR, 3' base = allele
    bad=[];n=0
    for pair in ["A/G","C/T","A/T","C/G"]:
        a1,a2=pair.split("/")
        for k in (1,2):
            up,dn_=rnd(90),rnd(150)
            E("([s,k])=>{document.getElementById('dgSeq').value=s;document.getElementById('dgAl').value=String(k);document.getElementById('dgTail').value=GEAR_TAIL_DEFAULT;document.getElementById('dgGo').click()}",[up+"["+pair+"]"+dn_,k]); pg.wait_for_timeout(120)
            r=E("([s,k])=>designGEAR(s,{tm:60,tailed:k,tail:GEAR_TAIL_DEFAULT})",[up+"["+pair+"]"+dn_,k])
            txt=E("()=>document.getElementById('dgOut').innerText").replace("\n"," ").replace("\t","").replace(" ","")
            for x in r["res"]:
                n+=1; kk=x["tailed"]-1
                want=[(DT if kk==0 else "")+FAM+x["as"]["p1"],(DT if kk==1 else "")+HEX+x["as"]["p2"]]
                for w in want:
                    if w not in txt: bad.append(("order",pair,k))
                S3=x["cr"]["size"]
                if f"{S3+21}and{S3+21+40}bp" not in txt: bad.append(("bands",pair,k))
    out["dual_random_checked"]=n; out["dual_failures"]=bad[:6]
    # 6 routes into the tool
    r={}
    E("()=>__toolsGo('asp','','','',%s)"%json.dumps(EX)); pg.wait_for_timeout(500)
    r["toolsGo_asp"]=[E("()=>document.getElementById('ppMode').value"),vis(),E("()=>document.getElementById('apOut').innerText.length>50"),E("()=>document.getElementById('apSeq').value===%s"%json.dumps(EX))]
    E("()=>__toolsGo('kasp','','','',%s)"%json.dumps(EX)); pg.wait_for_timeout(500)
    r["toolsGo_kasp"]=[E("()=>document.getElementById('ppMode').value"),vis(),E("()=>document.getElementById('tkOut').innerText.length>50"),E("()=>document.getElementById('tkSeq').value===%s"%json.dumps(EX))]
    E("()=>{document.getElementById('grTail').value='';__toolsGo('gear','','','',%s)}"%json.dumps(EX)); pg.wait_for_timeout(500)
    r["toolsGo_gear"]=[E("()=>document.getElementById('ppMode').value"),vis(),E("()=>document.getElementById('grOut').innerText.length>50"),E("()=>document.getElementById('grSeq').value===%s"%json.dumps(EX))]
    E("()=>{document.getElementById('dgTail').value='';__toolsGo('dgear','','','',%s)}"%json.dumps(EX)); pg.wait_for_timeout(500)
    r["toolsGo_dgear"]=[E("()=>document.getElementById('ppMode').value"),vis(),E("()=>document.getElementById('dgOut').innerText.length>50"),E("()=>document.getElementById('dgSeq').value===%s"%json.dumps(EX))]
    for tool,want in [("kasp","kasp"),("gear","gear"),("dual_gear","dgear"),("allele_specific_primer","asp"),("primer_design",None)]:
        E("()=>{ppMode('std');location.hash='#browse'}"); pg.wait_for_timeout(400)
        E("([src,t])=>(0,eval)('('+src+')')({tool:t})",[OPEN_TOOL_SRC,tool]); pg.wait_for_timeout(1200)
        r["open_tool_"+tool]=[E("()=>document.getElementById('ppMode').value"),vis(),E("()=>location.hash")]
    E("()=>{ppMode('kasp');tTab('caps');tTab('pcr')}"); r["mode_kept_after_leaving"]=E("()=>document.getElementById('ppMode').value")
    out["routes"]=r
    out["record_button_source"]=E(r"()=>/Allele-Specific PCR \(AS-PCR\) compatible primers for/.test(toolBlock.toString())&&/Kompetitive Allele-Specific PCR \(KASP\) compatible primers for/.test(toolBlock.toString())&&/Gel-based Endpoint Allele Recognition \(GEAR\) primers for/.test(toolBlock.toString())&&/Dual Gel-based Endpoint Allele Recognition \(Dual-GEAR\) primers for/.test(toolBlock.toString())")
    import re as _re
    _row=_re.search(r'\["gear","Gel-based Endpoint Allele Recognition \(GEAR\) primer design",/(.*?)/\],',_t).group(1)
    out["search_rule_gear"]=[_row,[bool(_re.search(_row,q)) for q in ["gear primer design","design gear primers","gearbox"]]]
    _drow=_re.search(r'\["dual_gear","Dual Gel-based Endpoint Allele Recognition \(Dual-GEAR\) primer design",/(.*?)/\],',_t).group(1)
    out["search_rule_dual"]=[_drow,[bool(_re.search(_drow,q)) for q in ["dual gear primer design","dual-gear","design dual gear primers","gear primer design","gearbox"]],_t.index('["dual_gear","Dual Gel')<_t.index('["gear","Gel-based')]
    out["open_tool_lists_dual_gear"]="dual_gear:\"dgear\"" in _t and "kasp, gear, dual_gear, caps" in _t
    # 6b spelled-out abbreviations: each abbreviation used in a section must be defined in that section's own text
    E("()=>{['tpEx','apEx','tkEx','grEx','dgEx'].forEach(i=>document.getElementById(i).click());['tpGo','apGo','tkGo','grGo','dgGo'].forEach(i=>document.getElementById(i).click())}"); pg.wait_for_timeout(900)
    PH={"KASP":r"Kompetitive Allele-Specific PCR \(KASP\)","AS-PCR":r"Allele-Specific PCR \(AS-PCR\)","GEAR":r"Gel-based Endpoint Allele Recognition \(GEAR\)","Dual-GEAR":r"Dual Gel-based Endpoint Allele Recognition \(Dual-GEAR\)","ARMS":r"Amplification Refractory Mutation System \(ARMS\)",
        "SNP":r"single nucleotide polymorphism \(SNP\)","Tm":r"melting temperature,? \(?Tm","GC":r"guanine plus cytosine","nt":r"nucleotides?\s*\(nt\)","bp":r"base pairs,? ?\(?bp",
        "FAM":r"FAM \(carboxyfluorescein\)","HEX":r"HEX \(hexachlorofluorescein\)","TBE":r"Tris-borate-EDTA \(TBE\)","BLAST":r"Basic Local Alignment Search Tool \(BLAST\)","F₂":r"F₂ \(second filial generation\)"}
    spell={}
    for sid in ["ppStd","ppAsp","ppKasp","ppGear","ppDual"]:
        txt=E("(i)=>document.getElementById(i).textContent",sid)
        miss=[k for k,ph in PH.items() if _re0.search(r"(?<![A-Za-z-])"+_re0.escape(k)+r"(?![A-Za-z-])",txt) and not _re0.search(ph,txt)]
        spell[sid]=miss
    out["unspelled_abbreviations"]=spell
    # the tool is named "PCR primer design" (short form) in the tab, in the Genomic tools menu and in the CAPS finder's pointer
    out["tool_name_short"]=E("()=>({tab:document.querySelector('.ttab[data-t=pcr]').textContent,menu:TG.G.genomic.items.filter(i=>i[2]==='pcr').map(i=>i[0])})")
    out["tool_name_short_ok"]=(out["tool_name_short"]=={"tab":"PCR primer design","menu":["PCR primer design"]}) and ("primers from the PCR primer design tool:" in _t) and ("Polymerase chain reaction (PCR) primer design" not in _t)
    # 7 CAPS finder untouched
    E("(s)=>{tTab('caps');document.querySelector('#tzSeq').value=s;runCAPS();}",EX); out["caps_ok"]="enzymes cut only one allele" in E("()=>document.getElementById('tzOut').innerText")
    # screenshots of the three modes
    E("()=>{tTab('pcr')}")
    for m in ["std","asp","kasp","gear","dgear"]:
        E("(m)=>{ppMode(m);document.getElementById('cnPop')&&(document.getElementById('cnPop').style.display='none')}",m)
        if m=="kasp": E("()=>{document.getElementById('tkEx').click();document.getElementById('tkGo').click()}")
        if m=="gear": E("()=>{document.getElementById('grEx').click();document.getElementById('grGo').click()}")
        if m=="dgear": E("()=>{document.getElementById('dgEx').click();document.getElementById('dgGo').click()}")
        pg.wait_for_timeout(500); pg.locator("#tp-pcr").screenshot(path="/home/claude/work/dd_%s.png"%m)
    out["errors"]=errs[:8]
    print(json.dumps(out,indent=1)[:9000]); b.close()
