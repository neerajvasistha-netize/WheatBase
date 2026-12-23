"""Dec 2026: extend the In-silico expression (DEGs) module from the biotic diseases to the other atlas traits.
Search PubMed Central (open access) for wheat transcriptome papers per trait. Trait labels equal the atlas trait-class names (DIS list) so the
module can link DEGs to atlas loci of the same trait. Output candidates.tsv."""
import json,urllib.request,urllib.parse,time,csv,sys
Q={
"Drought stress":'(drought[tiab] OR "water deficit"[tiab] OR "water stress"[tiab] OR "water deficiency"[tiab] OR PEG[tiab])',
"Heat stress":'("heat stress"[tiab] OR "high temperature"[tiab] OR "heat shock"[tiab] OR "terminal heat"[tiab] OR "heat tolerance"[tiab])',
"Cold and frost stress":'("cold stress"[tiab] OR freezing[tiab] OR "frost"[tiab] OR "cold acclimation"[tiab] OR "chilling"[tiab] OR "low temperature"[tiab] OR "cold tolerance"[tiab])',
"Salinity stress":'(salt[tiab] OR salinity[tiab] OR NaCl[tiab])',
"Waterlogging stress":'(waterlogging[tiab] OR submergence[tiab] OR hypoxia[tiab] OR flooding[tiab])',
"Cadmium Toxicity":'(cadmium[tiab])',
"Aluminium toxicity":'(aluminum[tiab] OR aluminium[tiab])',
"Nitrogen use efficiency":'("nitrogen use efficiency"[tiab] OR "nitrogen deficiency"[tiab] OR "low nitrogen"[tiab] OR "nitrogen starvation"[tiab] OR "nitrate"[tiab] OR "nitrogen uptake"[tiab])',
"Phosphorus use efficiency":'("phosphorus deficiency"[tiab] OR "phosphate starvation"[tiab] OR "low phosphorus"[tiab] OR "phosphorus use efficiency"[tiab] OR "phosphate deficiency"[tiab])',
"Potassium use efficiency":'("potassium deficiency"[tiab] OR "low potassium"[tiab] OR "potassium starvation"[tiab])',
"Grain zinc (Zn)":'(zinc[tiab] OR "iron and zinc"[tiab] OR biofortification[tiab])',
"Grain iron (Fe)":'("iron deficiency"[tiab] OR "iron homeostasis"[tiab] OR "grain iron"[tiab])',
"Grain selenium (Se)":'(selenium[tiab])',
"Water use efficiency":'("water use efficiency"[tiab] OR "transpiration efficiency"[tiab])',
"Vernalization response":'(vernalization[tiab] OR vernalisation[tiab])',
"Photoperiod response":'(photoperiod[tiab] OR "day length"[tiab])',
"Days to heading":'("heading date"[tiab] OR "flowering time"[tiab] OR "heading time"[tiab] OR "days to heading"[tiab] OR "floral transition"[tiab] OR "spike development"[tiab] OR "inflorescence development"[tiab])',
"Earliness per se":'("earliness per se"[tiab])',
"Grain filling rate":'("grain filling"[tiab] OR "grain development"[tiab] OR "endosperm development"[tiab] OR "grain-filling"[tiab] OR "seed development"[tiab])',
"Seed dormancy":'("seed dormancy"[tiab] OR dormancy[tiab])',
"Pre-harvest sprouting":'("pre-harvest sprouting"[tiab] OR "preharvest sprouting"[tiab] OR "pre-harvest sprouting"[tiab])',
"Germination and seedling vigour":'(germination[tiab] OR "seedling vigor"[tiab] OR "seed vigor"[tiab])',
"Leaf senescence":'(senescence[tiab] OR "stay-green"[tiab])',
"Plant height":'("plant height"[tiab] OR dwarf[tiab] OR dwarfing[tiab] OR "Rht"[tiab] OR "stem elongation"[tiab] OR "internode elongation"[tiab])',
"Tiller number":'(tillering[tiab] OR "tiller number"[tiab] OR "tiller bud"[tiab] OR "tiller")',
"Lodging resistance":'(lodging[tiab] OR "stem strength"[tiab] OR "stem lignin"[tiab])',
"Glaucousness and cuticular wax":'("cuticular wax"[tiab] OR glaucousness[tiab] OR "epicuticular wax"[tiab] OR cuticle[tiab])',
"Plant architecture":'("leaf angle"[tiab] OR "plant architecture"[tiab] OR "leaf rolling"[tiab])',
"Spike morphology":'("spike morphology"[tiab] OR "spikelet"[tiab] OR "spike length"[tiab] OR "branched spike"[tiab] OR "paired spikelet"[tiab] OR "supernumerary spikelet"[tiab] OR "spike architecture"[tiab])',
"Fertile spikelet number":'("fertile spikelet"[tiab] OR "floret"[tiab] OR "floret fertility"[tiab] OR "grain number"[tiab] OR "grain number per spike"[tiab])',
"Awn traits":'(awn[tiab] OR awns[tiab])',
"Anther extrusion":'("anther extrusion"[tiab])',
"Male sterility and cytoplasmic male sterility":'("male sterility"[tiab] OR "male-sterile"[tiab] OR "male sterile"[tiab] OR anther[tiab] OR "pollen"[tiab] OR "thermo-sensitive"[tiab])',
"Hybrid necrosis":'("hybrid necrosis"[tiab] OR "hybrid weakness"[tiab] OR "heterosis"[tiab])',
"Thousand grain weight":'("grain weight"[tiab] OR "grain size"[tiab] OR "kernel weight"[tiab] OR "thousand grain weight"[tiab] OR "kernel size"[tiab] OR "grain length"[tiab])',
"Grain protein content":'("grain protein"[tiab] OR "protein content"[tiab] OR "storage protein"[tiab])',
"Starch content":'(starch[tiab] OR "amylose"[tiab])',
"Gluten strength and content":'(gluten[tiab] OR glutenin[tiab] OR gliadin[tiab] OR "dough"[tiab])',
"Grain hardness":'("grain hardness"[tiab] OR puroindoline[tiab] OR "kernel hardness"[tiab])',
"Yellow pigment content":'("yellow pigment"[tiab] OR carotenoid[tiab] OR "flour color"[tiab] OR "lipoxygenase"[tiab])',
"Purple pericarp":'(anthocyanin[tiab] OR "purple grain"[tiab] OR "grain color"[tiab] OR "grain colour"[tiab] OR "blue aleurone"[tiab] OR "red grain"[tiab] OR flavonoid[tiab])',
"Root system architecture":'("root system"[tiab] OR "root development"[tiab] OR "root growth"[tiab] OR "root architecture"[tiab] OR "lateral root"[tiab] OR "root hair"[tiab])',
"Chlorophyll content (SPAD)":'(chlorophyll[tiab] OR photosynthe*[tiab] OR "photosynthesis"[tiab] OR "chloroplast"[tiab])',
"Stomatal traits":'(stomata[tiab] OR stomatal[tiab])',
"Hessian fly":'("Hessian fly"[tiab] OR "Mayetiola destructor"[tiab])',
"English grain aphid":'(aphid[tiab] OR "Sitobion"[tiab] OR "Diuraphis"[tiab] OR "Russian wheat aphid"[tiab])',
"Wheat stem sawfly":'("stem sawfly"[tiab] OR "Cephus"[tiab])',
"Wheat blossom midge":'("wheat midge"[tiab] OR "Sitodiplosis"[tiab] OR "blossom midge"[tiab])',
"Wheat insect pests":'(insect[tiab] OR herbivore[tiab] OR "grain weevil"[tiab] OR "wheat curl mite"[tiab] OR mite[tiab] OR "green bug"[tiab] OR "Schizaphis"[tiab])',
"Tissue culture response and totipotency":'("callus"[tiab] OR "regeneration"[tiab] OR "somatic embryogenesis"[tiab] OR "tissue culture"[tiab] OR "shoot regeneration"[tiab] OR "transformation efficiency"[tiab])',
"Herbicide resistance":'(herbicide[tiab] OR glyphosate[tiab] OR "safener"[tiab])',
"Radiation use efficiency":'("UV-B"[tiab] OR "ultraviolet"[tiab] OR "high light"[tiab] OR "light stress"[tiab] OR "shade"[tiab])',
"Biological nitrification inhibition":'("nitrification inhibition"[tiab] OR "rhizosphere"[tiab] OR "root exudate"[tiab] OR "plant growth-promoting"[tiab] OR "arbuscular"[tiab] OR "mycorrhiz"[tiab] OR "microbiome"[tiab])',
}
base='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
def get(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as e: time.sleep(3)
    raise RuntimeError(u)
rows={}
RET=int(sys.argv[1]) if len(sys.argv)>1 else 150
for tr,q in Q.items():
    term=f'(wheat[tiab] OR Triticum[tiab]) AND (RNA-seq[tiab] OR transcriptom*[tiab] OR "differentially expressed"[tiab] OR "gene expression"[tiab]) AND {q} AND open access[filter]'
    r=get(base+'esearch.fcgi?db=pmc&retmode=json&sort=relevance&retmax=%d&term='%RET+urllib.parse.quote(term))
    ids=r['esearchresult']['idlist'];print(tr,r['esearchresult']['count'],flush=True);time.sleep(0.4)
    for i in range(0,len(ids),100):
        s=get(base+'esummary.fcgi?db=pmc&retmode=json&id='+','.join(ids[i:i+100]));time.sleep(0.4)
        for k in s['result'].get('uids',[]):
            d=s['result'][k];doi=next((a['value'] for a in d.get('articleids',[]) if a['idtype']=='doi'),'')
            pmc=next((a['value'] for a in d.get('articleids',[]) if a['idtype']=='pmcid'),'PMC'+k)
            rec=rows.setdefault(pmc,{'pmcid':pmc,'title':d.get('title',''),'journal':d.get('fulljournalname',''),'year':d.get('pubdate','')[:4],'doi':doi,'first_author':(d.get('authors') or [{'name':''}])[0]['name'],'traits':set()})
            rec['traits'].add(tr)
with open('candidates.tsv','w',newline='') as f:
    w=csv.writer(f,delimiter='\t');w.writerow(['pmcid','year','first_author','title','journal','doi','traits'])
    for r in sorted(rows.values(),key=lambda r:r['year'],reverse=True): w.writerow([r['pmcid'],r['year'],r['first_author'],r['title'],r['journal'],r['doi'],'; '.join(sorted(r['traits']))])
print('total',len(rows))
