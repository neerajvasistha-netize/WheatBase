# Major genes explorer: named genes of every trait (26 Dec 2026)

Request: "Add all major genes of all traits in the Major genes explorer."
The explorer (page pane `#tp-mgeviz`, trait list `#mgDis`) reads every record of class CG, DG or SG and lists its trait from the record's `disease` field,
so a gene appears under a trait as soon as a record of that class carries the trait. Nothing in the page code had to change except the pane text.

## What was done
1. `add_major_genes_batch3.py`
   * 16 records of `web/seed_mg01.json` that carried a generalised label ("Spike and grain traits (trait not stated)", "Yield components (trait not stated)",
     "Grain quality", "Spike length" for TaGW8-B1, "Gluten strength and content") were given the trait named in the source abstract
     (`_disease_was` keeps the old label): Q = Threshability; TaGW2-6A, TaGS3-4A/7D, TaCKX6-D1, TaSus1-7A/7B, TaSus2-2A/2B/2D = Thousand grain weight;
     TaGS5-3A and TaGW8-B1 = Kernel size; Glu-A1, Glu-B1, Glu-D1 = Gluten strength; NAM-A1 = Grain protein content.
   * `web/seed_mg02.json` (new, MG-0046 to MG-0067, class CG, grade A): TaGW2-6B and -6D, TaDA1-A (Kernel size); WFZP-A and -D (Supernumerary spikelets);
     Ms1 x2 (Male sterility); Psy1-A1 (Yellow pigment content); SBEIIa-A/B/D and TaMYB44-A/B/D (Amylose content); Vp-1B (Pre-harvest sprouting);
     TaTPP-7A, TaFT-D1 (Thousand grain weight); TaSPL17-A x2 (Grain number per spike, Thousand grain weight); TaNAC019-A/B/D (Grain gluten content).
     13 `PA_MG_` paper entries were added to `web/seed_ab01.json`, every citation checked against Crossref.
   * Positions: NCBI Gene (GCF_018294505.1, IWGSC RefSeq v2.1) for genes found by exact symbol or alias; for genes whose paper prints a TraesCS ID, the IWGSC v1.1
     gene model (midpoint from `curation/liftover_tools/_ref_cache.json.gz`, length from `web/gb/genes_<chr>.json`). RefSeq v1.0 and the 13 cultivars by `relift.fix`.
2. `fix_generalised_gene_labels.py`: seven older DG records filed under "Grain quality" by an extraction placeholder ("trait as reported: Mineral / heavy metal trait")
   now carry the trait of the gene: Rht4 and Rht-B2 = Plant height; B1 (Wang 2020, Mellers 2020) = Awning; TaPIN1-6D = Tiller number (Yao et al. 2021);
   Vrn-B1 = Vernalization response; TaPr-1-13 = new class "Pathogen-induced PR-1 gene expression" (section Physiology; Lu et al. 2011 showed pathogen induction of 12 TaPr-1 genes, no phenotype).
3. Herbicide genes (Imi1, Imi2, Imi3) are in `curation/herbicide_major_genes_dec26_2026/`.
4. Page: pane text of the explorer rewritten, `seed_mg02.json` added to the seed list, bundles rebuilt (`web/fast/`), news line of 26 Dec 2026.

## Checks (headless Chromium, bundles on)
160,106 records (160,084 + 22); explorer lists 69 traits; no class CG/DG/SG record is left under a generalised label; new genes found by the Home search box;
Meta-QTL run finished (975 clusters, 12,881 loci) with no page error.

## Genes not added, with the reason
* Rht8 (assembly position on chrUn), Rht12, Rht13, GNI-A1, TaTGW6, TaTB1 (homoeolog or gene ID not verifiable), TaCol-B5 (no ID in an accessible source).
* Eps-D1/ELF3 (candidate gene only, not a confirmed locus).
* Vrn-D3, Vrn-A2/ZCCT, Ppo-A1/Ppo-D1, CBF/Fr-A2, Ms2, Ms45, Rf1: not added in this batch because no verified ID, position and citation could be matched for each; add when the owner supplies the papers.
* TaGW7-A1/B1/D1 (only v1.0-annotation IDs, not resolvable to v1.1/v2.1 positions), TaMKK3-A/TaPHS1 (identity mismatch between papers).
* TaSPL17-B/D (barely expressed; only the A copy is reported), Ms-D1 on 4D (only the B copy is expressed), TaSus1-7D (no divergence reported).

## Tools and versions
Python 3.13.18; Playwright for Python 1.63.0 with Chromium 158.0.8127.88; NCBI E-utilities (Gene, PubMed, PMC); Ensembl REST (used only to check, not for coordinates);
Crossref REST API; OpenAlex API; IWGSC RefSeq v2.1 (GCF_018294505.1) and v1.1 annotation liftover cache of this repository.
