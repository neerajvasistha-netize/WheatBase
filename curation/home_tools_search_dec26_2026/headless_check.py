import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--js-flags=--max-old-space-size=4096'])
    errs=[]
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.goto('http://127.0.0.1:8777/index.html',timeout=240000)
    pg.wait_for_selector('#mgHome',timeout=120000); pg.wait_for_timeout(7000)
    try: pg.get_by_role('button',name='I understand').click(timeout=4000)
    except Exception: pass
    pg.wait_for_timeout(800)
    codes=pg.evaluate("()=>[...document.querySelectorAll('.mgtiles[data-pane=quick] .mgtile')].map(t=>[t.dataset.go,t.querySelector('span:nth-of-type(2)')?.textContent||t.textContent])")
    res=[]
    for code,lab in codes:
        pg.evaluate("()=>{location.hash='#browse';}"); pg.wait_for_timeout(300)
        pg.evaluate(f"()=>window.WTM_go('{code}')"); pg.wait_for_timeout(900)
        info=pg.evaluate("""()=>{const v=document.querySelector('.view.on');const on=document.querySelector('.view.on .gbtn[aria-pressed=true],.view.on .gbtn.on,.view.on .gbtn[aria-selected=true],.view.on .gbtn.cur');return {hash:location.hash,view:v?v.id:null,btn:on?on.dataset.gid:null,h2:(v&&v.querySelector('h2'))?v.querySelector('h2').textContent.slice(0,50):null}}""")
        res.append((code,info))
        print(code,json.dumps(info))
    # search flows
    def flow(q,click=None):
        pg.evaluate("()=>{location.hash='#browse';}"); pg.wait_for_timeout(400)
        pg.fill('#mgsIn',q); pg.wait_for_timeout(700)
        if click: pg.click(click)
        else: pg.keyboard.press('Enter')
        pg.wait_for_timeout(1500)
        return pg.evaluate("()=>({hash:location.hash,q:(document.getElementById('q')||{}).value,count:(document.getElementById('countLine')||{}).textContent,pop:document.getElementById('hsRes').hidden,trait:(document.getElementById('trLab')||{}).textContent,h2:document.querySelector('.view.on h2')?.textContent.slice(0,40)})")
    print('enter Tsn1',flow('Tsn1'))
    print('enter stripe',flow('stripe'))
    print('click trait',flow('fertility','#hsRes .hsr[data-k=trait]'))
    print('click tool',flow('primer','#hsRes .hsr[data-k=tool]'))
    print('enter region',flow('6A:26.5-26.8'))
    print('genome gbQ',pg.evaluate("()=>(document.getElementById('gbQ')||{}).value"))
    print('enter mqtl',flow('meta-qtl'))
    print('enter nothing',flow('zzzzqq'))
    print('enter question',flow('Which loci control spot blotch resistance?'))
    print('ERR',errs)
    b.close()
