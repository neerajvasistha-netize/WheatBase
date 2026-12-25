"""Contribute form: a visible way to propose a trait that is not in the atlas list (Add, Edit and bulk CSV).
Run from the repository root:  python3 -I curation/contribute_newtrait_dec25_2026/apply_newtrait.py web/index.html
Idempotent: every replacement is skipped when it has already been made."""
import sys
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
n_done = 0

def rep(old, new, must=True):
    global s, n_done
    if new in s:
        return
    if old not in s:
        if must:
            raise SystemExit("anchor not found: " + old[:90])
        return
    assert s.count(old) == 1, ("anchor is not unique: " + old[:90], s.count(old))
    s = s.replace(old, new, 1)
    n_done += 1

# 1. fields of the record format (they also become columns of the bulk template and rows of the field guide)
rep('["disease","Trait/Character",1,"Choose from the list, or Other"],["trait_other","Other trait/character",0,"Only if Other was chosen"],',
    '["disease","Trait/Character",1,"Choose from the list, or Other (state below) for a trait that is not in the list"],["trait_other","Name of the new trait",0,"Only for a new trait: one trait, named as the paper names it"],'
    '["trait_group","Group of the new trait",0,"Only for a new trait: the trait group it belongs to (see the field guide)"],["trait_like","Closest trait already in the atlas",0,"Optional, only for a new trait"],["trait_def","How the paper defines the new trait",0,"Optional, only for a new trait: how it was measured"],')

# 2. helpers placed before the forms
rep('const CLSOPT=[["","Choose…"]].concat(CLS.map(c=>[c[0],c[1]]));',
 '''const CLSOPT=[["","Choose…"]].concat(CLS.map(c=>[c[0],c[1]]));
/* ---- a trait that is not in the list ---- */
const NEWT="Other (state below)";
const traitGroups=()=>TRAIT_TREE.flatMap(([top,cats])=>cats.map(c=>[c[1][0],top+": "+c[0]]));
const groupSel=(id,val)=>`<select id="${id}"><option value="">Choose…</option>${TRAIT_TREE.map(([top,cats])=>`<optgroup label="${E(top)}">${cats.map(c=>`<option value="${E(c[1][0])}"${c[1][0]===val?" selected":""}>${E(c[0])}</option>`).join("")}</optgroup>`).join("")}<option value="Unsure"${val==="Unsure"?" selected":""}>Not sure: the curator will decide</option></select>`;
const ONET=/(\\s(and|&|or)\\s|[\\/;,+])/i;
const oneTrait=n=>!ONET.test(String(n||""));
/* the trait chooser: a search box, the list, a button for a trait that is not in the list, and the fields of a new trait */
function traitBox(p,v,cur){v=v||{};const list=disList().filter(x=>x!==NEWT),opts=[["","Choose…"],[NEWT,"➕ New trait: mine is not in this list"]].concat((cur&&!list.includes(cur)?[cur]:[]).concat(list).map(x=>[x,x]));
  return `<div class="w2 ctb-trait"><label>Trait/Character${p==="cf_"?' <b class="req">*</b>':""}<input id="${p}dsearch" type="search" placeholder="Type to search ${list.length} traits (for example spot blotch, grain zinc, awn length)" autocomplete="off" spellcheck="false"></label>
   ${sel(p+"disease",opts,cur||v.disease||"")}<p class="hint"><span id="${p}dcount"></span> <button type="button" class="ctb-link" id="${p}newtrait">My trait is not in this list: add a new trait</button></p>
   <div id="${p}otherw" class="ctb-grid ctb-newtrait" hidden><p class="w2 small"><b>New trait.</b> Name one trait only, as the paper names it (for example “Grain zinc concentration”, not “Grain iron and zinc”). If the paper reports two traits, submit one record for each. The curator checks the name and adds it to the atlas.</p>
   ${lab("Name of the new trait",1,inp(p+"trait_other",v.trait_other))}${lab("Trait group",1,groupSel(p+"trait_group",v.trait_group||""))}
   ${lab("Closest trait already in the atlas (optional)",0,`<input id="${p}trait_like" type="text" list="${p}tlist" value="${E(v.trait_like||"")}" autocomplete="off"><datalist id="${p}tlist">${list.map(x=>`<option value="${E(x)}">`).join("")}</datalist>`)}
   ${lab("How the paper defines or measures it (optional)",0,inp(p+"trait_def",v.trait_def))}</div></div>`;}
const bindOther=(p)=>{const s=$$("#"+p+"disease"),w=$$("#"+p+"otherw");if(!(s&&w))return;const f=()=>{w.hidden=!/^Other/.test(s.value);};s.onchange=f;f();
  const q=$$("#"+p+"dsearch"),c=$$("#"+p+"dcount"),all=[...s.options].map(o=>({v:o.value,t:o.text,k:o.value===""||o.value===NEWT}));
  if(q)q.oninput=()=>{const t=q.value.trim().toLowerCase(),cur=s.value,keep=all.filter(o=>o.k||!t||o.t.toLowerCase().includes(t)||o.v===cur);
    s.innerHTML=keep.map(o=>`<option value="${E(o.v)}"${o.v===cur?" selected":""}>${E(o.t)}</option>`).join("");const m=keep.filter(o=>!o.k).length;
    s.size=t?Math.min(8,keep.length):1;if(c)c.textContent=t?(m?m+" trait"+(m>1?"s":"")+" match; click one to choose it.":"No trait matches."):"";};
  s.setAttribute("aria-label","Trait list");const b=$$("#"+p+"newtrait");if(b)b.onclick=()=>{if(q){q.value="";q.oninput();}s.value=NEWT;f();const n=$$("#"+p+"trait_other");if(n)n.focus();};f();};
const newTraitOf=p=>({name:g(p+"trait_other"),group:g(p+"trait_group"),like:g(p+"trait_like"),def:g(p+"trait_def")});''')
OLDBIND='const bindOther=(p)=>{const s=$$("#"+p+"disease"),w=$$("#"+p+"otherw");if(s&&w){const f=()=>{w.hidden=!/^Other/.test(s.value);};s.onchange=f;f();}};'
if OLDBIND in s:
    i=s.index(OLDBIND); s=s[:i]+s[i+len(OLDBIND):].lstrip("\n"); n_done+=1

# 3. the three forms
rep('''${lab("Trait/Character",1,sel("cf_disease",[["","Choose…"]].concat(disList()),v.disease||""))}<label id="cf_otherw" hidden>Name of the trait <b class="req">*</b>${inp("cf_trait_other",v.trait_other)}</label>''',
    '''${traitBox("cf_",v)}''')
rep('''${lab("Trait/Character",0,sel("ef_disease",optWith(disList(),r.disease),r.disease||""))}<label id="ef_otherw" hidden>Name of the trait <b class="req">*</b>${inp("ef_trait_other","")}</label>''',
    '''${traitBox("ef_",{},r.disease)}''')
rep('bindOther("cf_");}', 'bindOther("cf_");}')

# 4. validation: new trait needs a name (one trait), a group
rep('''if(r.disease&&/^Other/.test(r.disease)&&!r.trait_other)errs.push(pre+"the other disease or trait");''',
    '''if(r.disease&&/^Other/.test(r.disease)){if(!r.trait_other)errs.push(pre+"the name of the new trait");else if(!oneTrait(r.trait_other))errs.push(pre+"one trait only in the name of the new trait (submit one record for each trait)");if(!r.trait_group)errs.push(pre+"the group of the new trait");}''')
# bulk: a trait typed in the disease column that is not in the list is a new trait
rep('''CUR.bulk=rows.map(r=>{const o={};h.forEach((k,i)=>o[k]=(r[i]||"").trim());o.doi=(o.doi||"").replace(/^https?:\\/\\/(dx\\.)?doi\\.org\\//i,"");const er=[];checkRec(o,er);''',
    '''CUR.bulk=rows.map(r=>{const o={};h.forEach((k,i)=>o[k]=(r[i]||"").trim());o.doi=(o.doi||"").replace(/^https?:\\/\\/(dx\\.)?doi\\.org\\//i,"");
      if(o.disease&&!/^Other/.test(o.disease)){const hit=disList().find(x=>x.toLowerCase()===o.disease.toLowerCase());if(hit)o.disease=hit;else{if(!o.trait_other)o.trait_other=o.disease;o.disease=NEWT;}}const er=[];checkRec(o,er);''')

# 5. edit tab: a new trait carries its group and closest trait
rep('''sub.edit={record_id:r.id,record_name:r.name,changes:ch,flag,reason:g("cx_why")};sub.evidence=ev;}}''',
    '''sub.edit={record_id:r.id,record_name:r.name,changes:ch,flag,reason:g("cx_why")};sub.evidence=ev;
      if(/^Other/.test(g("ef_disease"))){const nt=newTraitOf("ef_");if(!nt.name)errs.push("the name of the new trait");else if(!oneTrait(nt.name))errs.push("one trait only in the name of the new trait");if(!nt.group)errs.push("the group of the new trait");sub.edit.new_trait=nt;}}}''')

# 6. the text sent by email, the review card and the approved record
rep('''Record ${i+1}: ${r.name} | ${r.cls} | ${r.disease}${r.trait_other?" ("+r.trait_other+")":""} |''',
    '''Record ${i+1}: ${r.name} | ${r.cls} | ${r.disease}${r.trait_other?" ("+r.trait_other+")":""}${r.trait_other?" [NEW TRAIT; group: "+(r.trait_group||"?")+"; closest in atlas: "+(r.trait_like||"none given")+(r.trait_def?"; defined as: "+r.trait_def:"")+"]":""} |''')
rep('''if(s.edit){t+=`Edit of ${s.edit.record_id} (${s.edit.record_name})\\n`;''',
    '''if(s.edit){t+=`Edit of ${s.edit.record_id} (${s.edit.record_name})\\n`;if(s.edit.new_trait)t+=`  NEW TRAIT: ${s.edit.new_trait.name}; group: ${s.edit.new_trait.group||"?"}; closest in atlas: ${s.edit.new_trait.like||"none given"}${s.edit.new_trait.def?"; defined as: "+s.edit.new_trait.def:""}\\n`;''')
rep('''<td>${E(r.disease)}${r.trait_other?" ("+E(r.trait_other)+")":""}''',
    '''<td>${E(r.disease)}${r.trait_other?" ("+E(r.trait_other)+")":""}${r.trait_other?`<div class="small muted">new trait · group ${E(r.trait_group||"?")}${r.trait_like?" · closest: "+E(r.trait_like):""}${r.trait_def?" · "+E(r.trait_def):""}</div>`:""}''')
rep('''evidence:r.location,note:`Community contribution by ${credit}''',
    '''evidence:r.location,...(/^Other/.test(r.disease)&&r.trait_group?{trait_group:r.trait_group,trait_like:r.trait_like||""}:{}),note:`${/^Other/.test(r.disease)?`New trait proposed by the contributor (group: ${r.trait_group||"not given"}; closest trait in the atlas: ${r.trait_like||"none given"}${r.trait_def?"; defined as: "+r.trait_def:""}). `:""}Community contribution by ${credit}''')

# 7. the field guide lists the groups
rep('''["disease","allowed values","",disList().join("; ")],''',
    '''["disease","allowed values","",disList().join("; ")+". A trait that is not in the list can be typed here: it is read as a new trait, and trait_group is then required."],["trait_group","allowed values","",traitGroups().map(x=>x[0]+" = "+x[1]).join("; ")+"; Unsure"],''')

# 8. style
rep('.ctb-chg{outline:2px solid',
    '''.ctb-trait select{width:100%;margin-top:6px}.ctb-trait .hint{margin:4px 0 0}.ctb-link{border:0;background:none;padding:0;font:600 13px var(--body);color:var(--brand);text-decoration:underline;cursor:pointer}.ctb-newtrait{margin-top:8px;padding:10px 12px;border:1px solid var(--accent);border-radius:10px;background:color-mix(in srgb,var(--accent) 6%,var(--surface))}
.ctb-chg{outline:2px solid''')
open(path, "w", encoding="utf-8").write(s)
print("replacements made:", n_done)
