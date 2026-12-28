import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":840,"height":900},device_scale_factor=1.6)
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:m.type=="error" and errs.append(m.text))
    pg.goto("file:///home/claude/work/gvtb/harness.html");pg.wait_for_timeout(500)
    svgs=pg.query_selector_all("svg")
    print("svgs",len(svgs),"errors",errs)
    for i,s in enumerate(svgs): s.screenshot(path=f"/tmp/gvtb_{i}.png")
    pg.screenshot(path="/tmp/gvtb_all.png",full_page=True)
    b.close()
