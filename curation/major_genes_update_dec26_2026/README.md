# Major genes update, 26 Dec 2026

Source: 25 papers supplied by the owner in `Downloads/Major_genes` (26 PDFs; `science.1094305.pdf` also carries the pages of another article before the VRN2 paper). Supplementary files were not supplied and were not read.

## What changed

* `web/seed_mg03.json`: 45 new gene records, MG-0068 to MG-0112, one record per paper, gene and trait. They are listed in the Major genes explorer (classes CG and DG) under the trait named in the paper.
* Eight existing records received the new information (appended to the note, with a curation line): Vrn-A1 (MG-0005), Vrn-B1 (MG-0006), Ppd-A1 (MG-0003), Ppd-D1 (MG-0004), Ppd-B1 (MG-0023), Vrn-B3 (MG-0008, Yan et al. 2006), and the two Rht12 records in `seed_ex07.json` (EXB084901, EXB084902; pointer to the cloned gene).
* `web/seed_ab01.json`: one `PA_` paper entry for each new source (citations from Crossref, `crossref_meta.json`; Gasperini et al. 2012 from PubMed, see below).
* `web/index.html`: two new trait classes in the Spike section, **Paired spikelets** and **Floret fertility**; `seed_mg03.json` added to the seed list; the explorer now shows, when several records describe one gene (same name and chromosome), the record that has a position.
* `web/fast/`: bundles rebuilt from a dump of the seed files (160,176 records).

## Genes and traits

| Gene | Trait (class) | Paper | Position |
|---|---|---|---|
| Rht8 (RNHL-D1; homoeologs RNHL-A1, RNHL-B1) | Plant height | Chai 2022, Dong 2026, Gasperini 2012 | RNHL-A1 2A, RNHL-B1 2B at RefSeq v2.1; Rht8 itself chromosome-only (2D, gene on an unplaced scaffold) |
| Rht12 (GA2oxidaseA13, TaGA2ox-A14) | Plant height | Buss 2020, Sun 2019 | RefSeq v2.1 5A:701,183,295-701,184,590 |
| Rht13 (autoactive NB-LRR) | Plant height | Borrill 2022 (cloned gene), Khalid 2023 (marker study; also Peduncle length, Grain yield) | CDC Stanley gene lifted to RefSeq through anchor genes; Khalid records chromosome-only |
| TB-A1, TB-B1, TB-D1 | Paired spikelets; TB-B1 also Plant height | Dixon 2018, Dixon 2020 | RefSeq v1.0 (A, D) and v2.1 (B) |
| Vrn-D4, VRN2 (ZCCT1/2), VRN-A2, VRN-B2 | Vernalization response | Kippes 2015, Yan 2004, Distelfeld 2009 | chromosome-only |
| Eps-D1 (TaELF3-D1, candidate) | Earliness per se | Zikhali 2016 | RefSeq v2.1 1D |
| TaFT-D1 (Vrn-D3) | Days to heading | Ma 2022 | chromosome-only (allele frequencies; the cloned gene is MG-0059) |
| TaGW7-A1, -B1, -D1 | Grain width, Grain length, Thousand grain weight | Wang 2019 | RefSeq v2.1 |
| TaTON1b-5A, -5B, -5D | Grain length, Thousand grain weight | D'Attilia 2026 (experiment in durum wheat; bread wheat orthologs shown) | RefSeq v2.1 (5A), v1.0 midpoint (5B, 5D) |
| TaMKK3-A (Phs-A1) | Seed dormancy; Pre-harvest sprouting | Torada 2016, Shorinola 2016, 2017 | chromosome-only (4A; unplaced scaffold) |
| GNI-A1 | Floret fertility | Sakuma 2019, Sakuma 2024 | chromosome-only (2A) |
| TaCol-B5 | Spikelet number per spike; Tiller number | Zhang 2022 | RefSeq v2.1 7B |
| Ppo-D1 | Grain polyphenol oxidase activity | Nakamaru 2025 | RefSeq v2.1 2D |
| Ms26 | Male sterility | Cigan 2017 | no chromosome in the paper |

Positions were never invented. A record is chromosome-only when the paper gives no gene ID or coordinate and no verifiable RefSeq match could be made (Rht8/RNHL-D1 and TaMKK3-A lie on unplaced scaffolds in RefSeq v2.1; GNI-A1, the VRN2 and ZCCT genes, Vrn-D4, Ms26 and the Khalid Rht13 marker study have no gene ID in the paper). The NCBI P450 704B1 genes of wheat were not used for Ms26 because their identity with Ms26 is not shown.

Rht13: CDC Stanley gene TraesSTA7B03G04247610 (7B:714,387,145-714,393,191 bp) was lifted onto RefSeq with `curation/pangenome_anchors_dec2026/relift.py` (anchor genes shared by the two assemblies). The RefSeq positions (about 714.48 Mb on v1.0 and 724.32 Mb on v2.1) are estimates; the Stanley coordinate is kept as the as-reported entry.

## Checks

* DOIs and bibliographic data: Crossref REST API (accessed 26 Dec 2026), `crossref_check.py` and `crossref_meta.json`. Kippes et al. 2015 is 10.1073/pnas.1514883112. Gasperini et al. 2012 (10.1093/jxb/ers138): Crossref currently returns a 2014 correction notice for this DOI, so volume, pages and title come from PubMed (PMID 22791821); the DOI is also printed on the paper.
* Rebuild and test: bundle values equal the seed values (only 6-decimal rounding differs, 113 values); 160,176 records load; no page errors; the explorer lists the new genes under their traits and chromosomes; a Meta-QTL run with the default locus types returned 975 clusters from 12,881 loci (the new gene records are not among the default QTL locus type).

## Tools and versions

Python 3.13.18, openpyxl 3.1.5, xlrd 2.0.2, pdftotext 24.02.0 (poppler), Playwright for Python 1.63.0 with Chromium 158.0.8127.88, git 2.43.0; Crossref REST API, NCBI E-utilities (Gene, PubMed) and Ensembl Plants REST (IWGSC_RefSeq_v2.1, PGSBv2.2 CDC Stanley), all accessed 26 Dec 2026; `relift.py` for RefSeq v1.0 and the 13 cultivar assemblies.

## Rebuild

`python3 -I curation/major_genes_update_dec26_2026/add_major_genes_batch4.py` (regenerates `seed_mg03.json` and applies the other edits; run on a clean `web/`), then rebuild the bundles as described in `curation/fastload_dec2026/README.md`.
