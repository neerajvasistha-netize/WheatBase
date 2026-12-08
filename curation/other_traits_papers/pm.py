import json,urllib.request,urllib.parse,time,sys
B="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
MAP='(QTL[tiab] OR QTLs[tiab] OR "quantitative trait locus"[tiab] OR "quantitative trait loci"[tiab] OR GWAS[tiab] OR "genome-wide association"[tiab] OR "association mapping"[tiab] OR "association analysis"[tiab] OR "linkage mapping"[tiab] OR "fine mapping"[tiab] OR "fine-mapping"[tiab] OR "map-based cloning"[tiab] OR "bulked segregant"[tiab] OR "QTL-seq"[tiab] OR "BSR-seq"[tiab] OR "genetic mapping"[tiab] OR "marker-trait association"[tiab])'
WH='(wheat[ti] OR "Triticum aestivum"[tiab] OR "Triticum durum"[tiab] OR "durum wheat"[tiab] OR "bread wheat"[tiab] OR "common wheat"[tiab] OR "Triticum turgidum"[tiab])'
G={
"Yield and yield components":'(yield[tiab] OR "grain weight"[tiab] OR "kernel weight"[tiab] OR "thousand-grain"[tiab] OR "thousand-kernel"[tiab] OR "grain number"[tiab] OR "kernel number"[tiab] OR "harvest index"[tiab] OR biomass[tiab])',
"Spike and grain morphology":'(spike[ti] OR spikelet[tiab] OR "spike length"[tiab] OR "kernel size"[tiab] OR "grain size"[tiab] OR "grain shape"[tiab] OR "kernel length"[tiab] OR "grain length"[tiab] OR "grain width"[tiab] OR "kernel width"[tiab] OR awn[tiab] OR "spike compactness"[tiab] OR "floret"[tiab] OR "grain morphology"[tiab])',
"Grain quality":'("grain quality"[tiab] OR "end-use quality"[tiab] OR "processing quality"[tiab] OR "protein content"[tiab] OR gluten[tiab] OR glutenin[tiab] OR gliadin[tiab] OR "grain hardness"[tiab] OR "kernel hardness"[tiab] OR starch[tiab] OR amylose[tiab] OR dough[tiab] OR "baking quality"[tiab] OR "milling"[tiab] OR "flour"[tiab] OR "zinc"[tiab] OR "iron"[tiab] OR "micronutrient"[tiab] OR "mineral"[tiab] OR "arabinoxylan"[tiab] OR "fructan"[tiab] OR "polyphenol oxidase"[tiab] OR "yellow pigment"[tiab] OR "carotenoid"[tiab] OR "grain colour"[tiab] OR "grain color"[tiab] OR "anthocyanin"[tiab] OR "test weight"[tiab] OR "falling number"[tiab] OR "semolina"[tiab] OR "noodle"[tiab] OR "phytate"[tiab] OR "selenium"[tiab] OR "lipoxygenase"[tiab])',
"Phenology":'(heading[tiab] OR flowering[tiab] OR anthesis[tiab] OR maturity[tiab] OR "earliness"[tiab] OR vernalization[tiab] OR photoperiod[tiab] OR "grain filling"[tiab])',
"Plant height":'("plant height"[tiab] OR dwarf*[tiab] OR "reduced height"[tiab] OR Rht[tiab] OR "peduncle length"[tiab] OR "internode"[tiab] OR lodging[tiab] OR "stem strength"[tiab])',
"Tillering and plant architecture":'(tiller*[tiab] OR "plant architecture"[tiab] OR "leaf angle"[tiab] OR "flag leaf"[tiab] OR "leaf area"[tiab] OR "leaf size"[tiab] OR "leaf width"[tiab] OR "stem diameter"[tiab] OR "stay-green"[tiab] OR "stay green"[tiab] OR "chlorophyll content"[tiab] OR "canopy"[tiab] OR "coleoptile"[tiab] OR "glaucousness"[tiab] OR "wax"[tiab])',
"Root system architecture":'(root[ti] OR roots[ti] OR "root system"[tiab] OR "root architecture"[tiab] OR "root length"[tiab] OR "seminal root"[tiab])',
"Pre-harvest sprouting and dormancy":'("pre-harvest sprouting"[tiab] OR "preharvest sprouting"[tiab] OR "seed dormancy"[tiab] OR "grain dormancy"[tiab] OR "seedling vigour"[tiab] OR "seedling vigor"[tiab] OR "seed vigor"[tiab] OR "germination"[tiab])',
"Vegetation indices and phenomics":'(NDVI[tiab] OR "vegetation index"[tiab] OR "vegetation indices"[tiab] OR "spectral reflectance"[tiab] OR "high-throughput phenotyping"[tiab] OR "UAV"[tiab] OR "canopy temperature"[tiab])',
"Water-soluble carbohydrates and photosynthesis":'("water-soluble carbohydrate"[tiab] OR "stem reserve"[tiab] OR "photosynthe*"[tiab] OR "carbon isotope"[tiab])',
}
def get(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as e: time.sleep(2+i*3); err=e
    raise err
hits={}
for g,q in G.items():
    term=f"{WH} AND {MAP} AND {q} NOT (review[pt] OR meta-QTL[tiab] OR MQTL[tiab] OR \"meta-analysis\"[tiab])"
    r=get(B+"esearch.fcgi?"+urllib.parse.urlencode({'db':'pubmed','term':term,'retmax':10000,'retmode':'json'}))
    ids=r['esearchresult']['idlist']; print(g,r['esearchresult']['count'],flush=True)
    for i in ids: hits.setdefault(i,[]).append(g)
    time.sleep(0.5)
json.dump(hits,open('pm_hits.json','w'))
print('unique',len(hits))
