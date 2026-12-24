import json, random
from playwright.sync_api import sync_playwright
random.seed(11)
def rnd(n): return "".join(random.choice("ACGT") for _ in range(n))
EXAMPLE="GATTGACAAAGTCACCACATGCACACATGCACCTCAGTCAACAGGTACGT[A/G]ATCTACAGCTGGACAAATAGCCTACCCATGTCAAGCTCTGCCGGGTGGAC"
def rc(s): return s[::-1].translate(str.maketrans("ACGT","TGCA"))
out={}
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.on("console", lambda m: errs.append("console:"+m.text[:200]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8766/index.html", wait_until="load", timeout=120000); pg.wait_for_timeout(8000)
    D=lambda seq,o: pg.evaluate("([s,o])=>designASP(s,o)",[seq,o])
    # 1 example, default options
    r=D(EXAMPLE,{"tm":60,"pmin":60,"pmax":300,"mm":True}); out["example_strands"]=[(x["orient"],x["as"]["L"],round(x["as"]["t1"],1),round(x["as"]["t2"],1),x["cr"]["p"],round(x["cr"]["t"],1),x["cr"]["size"],x["site"]) for x in r["res"]]
    # 2 independent check on random flanks for every SNP type
    bad=[];n=0
    for pair in ["A/G","C/T","A/T","C/G","A/C","G/T","G/A","T/C","T/A","G/C","C/A","T/G"]:
        a1,a2=pair.split("/")
        for k in range(4):
            up,dn=rnd(random.choice([80,150,250])),rnd(random.choice([80,150,250]))
            seq=up+"["+pair+"]"+dn
            for pmin,pmax in [(60,300),(100,250)]:
                r=D(seq,{"tm":60,"pmin":pmin,"pmax":pmax,"mm":True})
                if "err" in r: continue
                for x in r["res"]:
                    n+=1
                    if x["orient"]=="forward strand": U,Dn,A1,A2=up,dn,a1,a2
                    else: U,Dn,A1,A2=rc(dn),rc(up),rc(a1),rc(a2)
                    for pr,A in ((x["as"]["p1"],A1),(x["as"]["p2"],A2)):
                        if pr[-1]!=A or not U.endswith(pr[:-1]): bad.append(("as3prime",pair,x["orient"]))
                    amp=U[len(U)-(x["as"]["L"]-1):]+A1+Dn   # allele-1 template downstream of the primer start
                    size=x["cr"]["size"]
                    if not (pmin<=size<=pmax): bad.append(("size",pair,size))
                    if rc(x["cr"]["p"]) != amp[size-x["cr"]["L"]:size]: bad.append(("common",pair,x["orient"]))
                    exp=3 if sorted([a1,a2])!=["C","G"] else 2
                    if x["site"]!=exp: bad.append(("site",pair,x["site"]))
                    for vs,pr in ((x["v1"],x["as"]["p1"]),(x["v2"],x["as"]["p2"])):
                        if len(vs)!=3: bad.append(("nvar",pair)); continue
                        for v in vs:
                            diff=[i for i,(c,d) in enumerate(zip(pr,v["q"])) if c!=d]
                            if diff!=[len(pr)-x["site"]] or v["q"][-1]!=pr[-1]: bad.append(("mm",pair,diff))
    out["random_designs_checked"]=n; out["random_failures"]=bad[:10]; out["n_fail"]=len(bad)
    # 3 option none, errors
    r=D(EXAMPLE,{"tm":60,"pmin":60,"pmax":300,"mm":False}); out["none_variants"]=[len(x["v1"])+len(x["v2"]) for x in r["res"]]
    out["err_same"]=D("ACGTACGTACGTACGTACGTAC[A/A]ACGTACGTACGTACGTACGT",{"tm":60,"pmin":60,"pmax":300,"mm":True})
    out["err_fmt"]=D("ACGT[A/G",{"tm":60,"pmin":60,"pmax":300,"mm":True})
    out["err_short"]=D("ACGTACGTAC[A/G]ACGTACGTAC",{"tm":60,"pmin":60,"pmax":300,"mm":True})
    out["err_size"]=D(EXAMPLE,{"tm":60,"pmin":200,"pmax":100,"mm":True})
    # 4 UI: open the tool through the menu route, click example + design
    pg.evaluate("()=>{location.hash='#genomic'}"); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{window.__toolsGo?null:toolsHook(); window.__toolsGo('asp','','','','')}"); pg.wait_for_timeout(1500)
    out["pane_visible"]=pg.evaluate("()=>{const e=document.getElementById('tp-asp');return !!e && e.style.display!=='none'}")
    pg.evaluate("()=>{document.getElementById(\"apEx\").click();document.getElementById(\"apGo\").click();}"); pg.wait_for_timeout(800)
    txt=pg.inner_text("#apOut"); out["ui_text_head"]=txt[:420]; out["ui_has_footer"]="SantaLucia 1998" in txt and "10.1186/1746-4811-8-34" in txt
    out["ui_tables"]=pg.evaluate("()=>document.querySelectorAll('#apOut table').length")
    out["tab_label"]=pg.evaluate("()=>[...document.querySelectorAll('.ttab')].map(b=>b.textContent).filter(t=>/primer|CAPS/.test(t))")
    out["kasp_gone"]=pg.evaluate("()=>!document.getElementById('tp-kasp')&&!document.getElementById('tkGo')&&typeof runKASP==='undefined'")
    # CAPS still works
    pg.evaluate("(s)=>{document.querySelector('#tzSeq').value=s; runCAPS();}", EXAMPLE); out["caps_ok"]="enzymes cut only one allele" in pg.inner_text("#tzOut")
    # search routing
    out["errors"]=errs[:8]
    print(json.dumps(out,indent=1)[:5000]); b.close()
