"""Fix the 'Save figure (PDF)' export of charts that draw labels with a white halo (the gene network, hub genes).
Problem (owner, 25 Dec 2026): the saved network showed big white patches and no gene names. The labels are drawn with
stroke="#fff" paint-order="stroke" (white outline first, black text on top). svg2pdf.js ignores paint-order, so the white
outline was painted over the black text.
Fix: for every text with paint-order stroke, the PDF copy gets a halo copy (stroke colour as fill and stroke) before the text,
and the text itself is drawn without stroke. Also: the caption height is now counted exactly (heading lines and the closing
sentence were missed, so long captions ran onto a second page) and the on-screen hint 'Drag a node to move it.' is left out of the PDF.
Idempotent. Run from the repo root: python3 -I curation/network_pdf_dec25_2026/apply_net_pdf.py"""
import sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
FIX2_OLD='x.setAttribute("stroke-linejoin","round");});n.parentNode'
if "/*net-pdf-fix*/" in h:
    if FIX2_OLD in h:   # first version applied: narrow the halo to 2 units so it does not read as a white box
        h=h.replace(FIX2_OLD,'x.setAttribute("stroke-linejoin","round");x.setAttribute("stroke-width",Math.min(parseFloat(n.getAttribute("stroke-width"))||2,2));});n.parentNode')
        open(P,"w",encoding="utf-8").write(h);print("halo narrowed")
    else: print("already applied")
    sys.exit(0)
def rep(old,new,cnt=1):
    global h
    assert h.count(old)==cnt,(old[:60],h.count(old))
    h=h.replace(old,new)
rep('const cl=svg.cloneNode(true),a=[svg,...svg.querySelectorAll("*")],b=[cl,...cl.querySelectorAll("*")];',
    'const cl=svg.cloneNode(true),a=[svg,...svg.querySelectorAll("*")],b=[cl,...cl.querySelectorAll("*")],halos=[];')
rep('n.removeAttribute("class");n.removeAttribute("style");});\n      cl.querySelectorAll("title,desc").forEach(t=>t.remove());',
    'if(/^text$/i.test(n.tagName)){const po=cs.getPropertyValue("paint-order"),sk=cs.getPropertyValue("stroke"),sw=parseFloat(cs.getPropertyValue("stroke-width"));if(/^stroke/.test(po)&&sk&&sk!=="none"&&sw>0)halos.push(n);}\n'
    '        n.removeAttribute("class");n.removeAttribute("style");});\n'
    '      /*net-pdf-fix*/ /* svg2pdf.js ignores paint-order: draw the outline as a copy of the text under the text, and the text itself without outline */\n'
    '      halos.forEach(n=>{const sk=n.getAttribute("stroke"),halo=n.cloneNode(true);[halo,...halo.querySelectorAll("*")].forEach(x=>{x.setAttribute("fill",sk);x.setAttribute("stroke",sk);x.setAttribute("stroke-linejoin","round");x.setAttribute("stroke-width",Math.min(parseFloat(n.getAttribute("stroke-width"))||2,2));});n.parentNode.insertBefore(halo,n);[n,...n.querySelectorAll("*")].forEach(x=>x.setAttribute("stroke","none"));});\n'
    '      cl.querySelectorAll("text").forEach(t=>{if(/^Drag a node/.test(t.textContent))t.remove();});\n'
    '      cl.querySelectorAll("title,desc").forEach(t=>t.remove());')
rep('const capH=Math.min(60,doc.splitTextToSize(win(capText),TW).length*LH+6);',
    'const lastLine=`Vector figure exported from ${ATLAS} (${REL}). Positions are compiled from published studies; verify against the original publication before use.`;\n'
    '    const capN=1+capLines.reduce((s,x)=>{doc.setFont("helvetica",x[0]==="b"?"bold":"normal");return s+doc.splitTextToSize(win(x[1]),TW).length;},0)+doc.splitTextToSize(win(lastLine),TW).length;\n'
    '    const capH=Math.min(90,capN*LH+5);')
rep('const availH=PH-17-y-capH-4-(legH?legH+4:0);','const availH=PH-19-y-5-capH-(legH?legH+4:0);')
open(P,"w",encoding="utf-8").write(h)
print("applied")
