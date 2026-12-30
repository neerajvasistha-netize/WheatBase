# Major genes update, batch 5, 30 Dec 2026

Source: 49 gene-reference papers (46 PDFs, 116 supplementary files) that the owner downloaded on 30 Dec 2026, plus three papers the owner supplied by hand afterwards (Yan et al. 2004, Zhang et al. 2022, Gasperini et al. 2012). Of the 49 papers, 26 were already covered by records in `seed_mg01` to `seed_mg03`; 23 had no Major genes record. The three hand-supplied papers were already covered too, so they added no records (see "Existing records checked").

## What changed

* `web/seed_mg06.json` (new, registered in `web/index.html` after `seed_mg05.json`): 38 gene records, MG-0113 to MG-0150, one record per paper, gene and trait, with a `sources` dictionary of 20 sources. They are listed in the Major genes explorer (class DG, trait named by the paper).
* `web/seed_ab01.json`: 22 new `PA_` paper entries (the 20 sources plus Wang et al. 2015a and 2015b, see below). Citations were checked against Crossref (`crossref_check.py`, `crossref_meta.json`, 23 DOIs).
* `web/index.html`: one new trait class, **Frost tolerance** (Abiotic section), for Fr-A2.
* Notes appended to existing records: MG-0005 (Vrn-A1, Zhu et al. 2014) and the nine TaGW7 records MG-0089 to MG-0097 (Wang et al. 2015, rice background of the same gene family).
* Wording corrected in two existing records after reading the full texts: MG-0084 (VRN2, Yan et al. 2004) and MG-0072 (Rht8, Gasperini et al. 2012); see below.
* `web/fast/`: bundles rebuilt from a dump of the seed files (160,214 records: 160,176 + 38). `papers.json` 3,828 to 3,850 entries, `sources.json` 4,028 to 4,048.

## New records

| Trait (class) | Genes | Papers | Position |
|---|---|---|---|
| Frost tolerance | Fr-A2 (CBF cluster) x2 | Zhu 2014, Vágújfalvi 2003 | Zhu: RefSeq v2.1 5A 523.73 to 523.86 Mb; Vágújfalvi chromosome-only |
| Earliness per se; Spikelet number per spike | Eps-Am1 (TaELF3-A1, candidate) | Alvarez 2016 | RefSeq v2.1 1A |
| Vernalization response | VRN-A2, VRN-B2, VRN-D2 | Kippes 2016 | chromosome-only |
| Days to heading | FT-A1 (Vrn-A3) 7A, TaFT-D1 7D | Bonnin 2008 | RefSeq v2.1 |
| Male sterility | TaMs45-A, -B, -D; Ms2 x2 | Singh 2018; Ni 2017, Xia 2017 | chromosome-only |
| Restorer of fertility | Rf1 x2, Rf3 | Geyer 2018, Melonek 2021 | chromosome-only |
| Plant height | Rht4, Rht5, Rht8, Rht9, Rht12, Rht13 | Ellis 2005 | chromosome-only |
| Plant height | Rht8 x2 | Korzun 1998, Worland 1998 | chromosome-only (2D) |
| Plant height, Grain yield | Rht12 x2 | Bian 2023 | the MG-0073 coordinates (RefSeq v2.1 5A) |
| Grain polyphenol oxidase activity | Ppo-A1 x3 | Sun 2005, He 2007, Sun 2011 | RefSeq v2.1 2A |
| Grain polyphenol oxidase activity | PPO-B2, PPO-D2 | Beecher 2012 | RefSeq v2.1 2B, 2D |
| Grain polyphenol oxidase activity | Ppo-D1 x2 | He 2007, Beecher 2012 | the MG-0111 coordinates (RefSeq v2.1 2D) |
| Thousand grain weight; Grain yield | TaTGW6-A1 x2 | Hanif 2016 | chromosome-only (3A) |
| Seed dormancy | PM19-A1, PM19-A2 | Barrero 2015 | RefSeq v2.1 4A |

Sixteen records carry a position, each with all 15 assembly entries (RefSeq v2.1, RefSeq v1.0 and the 13 cultivars). Gene positions come from NCBI Gene (RefSeq v2.1 annotation, GCF_018294505.1), reached from the GenBank accessions or gene names in each paper (`ncbi_positions.py`, `ncbi_positions.json`; start and end are the smaller and larger of the chromosome start and stop NCBI returns). RefSeq v1.0 and the cultivar positions were obtained with `curation/pangenome_anchors_dec2026/relift.py`. Everything else is chromosome-only: positions were not invented where a paper gives no gene ID or coordinate.

## Papers that gave no new record

* Massa 2007: no record. The paper gives no gene or locus that fits a Major genes record.
* Beecher 2012: the paper reports no 2A QTL, so none was recorded; the 2B and 2D genes are recorded.
* Wang et al. 2015a and 2015b (rice, TaGW7 family): added only as `PA_` entries and as notes on MG-0089 to MG-0097, because the work was done in rice.

## Existing records checked against full texts

* TaCol-B5 (MG-0109, MG-0110, Zhang 2022): fully verified (3.5 spikelet nodes per spike, 3.4 grains per spike, 1.3 spikes per plant, TaK4, emmer, QSns.osu-7B on 7BL, TraesCS7B02G400600); no change.
* VRN2 (MG-0084, Yan 2004): "two tandem zinc-finger and CCT-domain genes" became "two genes, ZCCT1 and ZCCT2, with a putative zinc finger in the first exon and a CCT domain in the second".
* Rht8 (MG-0072, Gasperini 2012): "GA-sensitive semi-dwarfing gene" became "semi-dwarfing gene traditionally classified as GA-sensitive"; the brassinosteroid statement now reads "the reduced elongation is possibly due to a reduced sensitivity to brassinosteroids", as the paper words it. The PDF carries an overlaid cadmium article, so only `pdftotext -raw` text was used.
* Both records have a curation line "wording checked against the full text of ..., 30 Dec 2026".

## Wording checks on the new records

Every claim in the 38 new records was held against the paper text. Statements that came from notes and were not in the papers were removed or rewritten before the rebuild: Fr-A2 (Vágújfalvi) "5Am" became "5A of diploid wheat"; Alvarez ELF3 (a high-density genetic and physical map identified ELF3 as a strong candidate; ELF3 and PPD1 interact significantly for heading time, P < 0.0001, and spikelets per spike, P < 0.05); Bian 2023 BIX (predominant combination with Rht-D1b, Rht8 and Rht24b, tandem duplication, first appears in wild emmer, about 70 % frequency, 700 of 1,005); Ellis Rht13 (removed "the effects are additive"); Beecher HEP and the PPO-B2 GenBank statement (HQ228150 for PPO-B2a, JN632508 for PPO-B2c); Barrero RNAi (three of four lines silenced the target; dormancy decreased in lines 2, 3 and 4 but not line 1; the PM_EX line is attributed to Shorinola 2017, see MG-0104 to MG-0106). Numbers checked against the texts include Alvarez 6.4, 1.1, 7.2 and 3.8, KU570055 and AC270217.1, Barrero 5 to 40 % and 7123764 and 7174272, and the Kippes statements that a non-functional VRN-A2 allele is present in most polyploid wheats and that VRN-B2 is deleted in tetraploid wheat.

## Checks after the rebuild

* The page was loaded from the seed files with the bundles disabled and 160,214 records dumped (no page errors); `build_core.py` rebuilt `web/fast/` (61 files packed, 166.9 MiB to 25.0 MiB); the page was loaded from the new bundles and dumped again. Both dumps have the same ids (160,214), and every scalar field, note and evidence text is equal. The only differences are those the bundles have by design: cultivar assembly entries are loaded on demand, `trait_kind` "named" is stored as empty, the internal fields `_pve_rejected` and `_disease_was` are not kept, `chr` is absent instead of null, and floats are written with 6 decimals.
* Page from the new bundles: Frost tolerance is in the trait menu (2 records); the Major genes explorer lists all new genes under their traits (clicking each square of Frost tolerance, Male sterility, Restorer of fertility, Grain polyphenol oxidase activity, Seed dormancy, Thousand grain weight, Earliness per se, Vernalization response, Days to heading and Plant height shows Fr-A2, TaMs45, Ms2, Rf1, Rf3, Ppo-A1, PPO-B2, PPO-D2, Ppo-D1, PM19-A1, PM19-A2, TaTGW6-A1, Eps-Am1, VRN-A2, VRN-B2, VRN-D2, FT-A1, TaFT-D1, Rht4, Rht5, Rht8, Rht9, Rht12 and Rht13).
* Meta-QTL run (home page defaults): 968 clusters from 12,918 loci, and Meta-GWAS 1,628 regions, both unchanged from the 29 Dec 2026 build (gene records are not among the default QTL locus type). No page errors.
* The 48 EXB records (EXB031037 to EXB031084) that differed from an older dump are the Hu et al. 2021 seed coat colour corrections committed on 29 Dec 2026 (`curation/hu2021_seedcoat_dec29_2026/`), not a stale bundle. The core bundle files store text columns as indices into dictionaries, so adding the new strings shifted the indices of about 24,000 older records; their decoded values are unchanged (the page-level comparison above is the check).

## Tools

Python 3.13.18; Playwright for Python 1.63.0 with Chromium 158.0.8127.88 (page dumps and checks); git 2.43.0; poppler pdftotext 24.02.0 (paper texts); openpyxl 3.1.5; Crossref REST API (accessed 30 Dec 2026); NCBI E-utilities elink and esummary (accessed 30 Dec 2026); Ensembl Plants REST (gene lookups); the atlas's own builder `curation/fastload_dec2026/build_core.py`, whose gunzip routine is fflate 0.8.4 bundled with esbuild 0.28.2. Generator: `add_major_genes_batch5.py` (idempotent).
