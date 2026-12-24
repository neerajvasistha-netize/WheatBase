"""Run the page's Meta-QTL, Meta-GWAS and pleiotropic-loci analyses headless and print the counts. Usage: python3 -I meta_check.py <web dir> [port]"""
import sys, os, subprocess, time
from playwright.sync_api import sync_playwright
web = os.path.abspath(sys.argv[1]); port = sys.argv[2] if len(sys.argv) > 2 else '8768'
srv = subprocess.Popen([sys.executable, '-m', 'http.server', port, '--bind', '127.0.0.1'], cwd=web, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    time.sleep(2)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--js-flags=--max-old-space-size=6144']); pg = b.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(f'http://127.0.0.1:{port}/index.html', timeout=300000)
        pg.wait_for_function("()=>typeof st!=='undefined'&&Object.keys(st.reports).length>150000", timeout=600000)
        pg.wait_for_timeout(20000)
        pg.evaluate("()=>{window.__done=false;META.busy=false;PANLIST=null;runPMQ(()=>{try{runPMG();runPMI();}catch(e){console.error(e)}window.__done=true})}")
        pg.wait_for_function("()=>window.__done===true", timeout=600000)
        r = pg.evaluate("()=>({mq:PMQ&&PMQ.res&&PMQ.res.length, mqrec:PMQ&&PMQ.o&&PMQ.o.nRec, mg:PMG&&PMG.sig&&PMG.sig.length, pl:(typeof PMILIST!=='undefined'&&PMILIST)?PMILIST.length:null})")
        print('Meta-QTL clusters:', r['mq'], '| loci used:', r['mqrec'], '| Meta-GWAS regions:', r['mg'], '| pleiotropic list:', r['pl'])
        print('page errors:', errs[:3])
        b.close()
finally:
    srv.terminate()
