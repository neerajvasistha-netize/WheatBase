# Sensitivity genes and Susceptibility genes (26 Dec 2026)

Owner's request: sensitivity and susceptibility are two different classes of gene. The Major genes explorer had one section
called "Susceptibility genes", but all of its 36 records are effector (toxin) sensitivity genes (Tsn1, Snn1 to Snn7 and their
copies, Tsc1, Tsc2). The section was split in two.

## Classes
| Class code | Section in the Major genes explorer | Meaning | Records |
|---|---|---|---|
| `SG` | Sensitivity genes | Host gene that makes the plant sensitive to a necrotrophic effector (toxin); loss of the gene gives insensitivity | 36 (unchanged) |
| `SU` | Susceptibility genes | Host susceptibility (S) gene that helps the pathogen to infect; loss of function or knockdown raises resistance | 13 (new) |

Grade for `SU`: A = loss-of-function mutant, TILLING, TALEN or CRISPR line shown to give resistance in wheat; B = knockdown (VIGS or RNAi) only.

## Files
- `edit_index_susceptibility.py`: every edit to `web/index.html` (class lists, labels, new pane `tp-susgene`, `runSU()`, tool-group and sort lists).
- `add_susceptibility_genes_batch1.py`: builds `web/seed_mg04.json` (13 records `SU-0001` to `SU-0013`), the five `PA_SU_*` paper entries in `seed_ab01.json`, and registers the seed file in index.html.
- `crossref_check.py`, `crossref_meta.json`: Crossref check of the five DOIs.

## Papers added (all checked against Crossref and PubMed or PMC full text)
| Source key | Gene | Trait | Evidence | DOI |
|---|---|---|---|---|
| SU_Wang2014 | TaMLO-A1, -B1, -D1 (5A, 4B, 4D) | Powdery mildew | TALEN triple mutant, heritable broad-spectrum resistance | 10.1038/nbt.2969 |
| SU_AcevedoGarcia2017 | TaMlo-A1, -B1, -D1 (5A, 4B, 4D) | Powdery mildew | TILLING mutants | 10.1111/pbi.12631 |
| SU_Li2022 | TaMLO-B1 Tamlo-R32 deletion (4B) | Powdery mildew | Targeted deletion, resistance without yield penalty | 10.1038/s41586-022-04395-9 |
| SU_He2023 | TaCIPK14-4A, -4B, -4D | Stripe rust | CRISPR/Cas9 triple mutant, broad-spectrum resistance | 10.1111/pbi.13956 |
| SU_Huai2020 | TaSTP13 (4A, 4B, 4D copies) | Stripe rust | VIGS knockdown reduces susceptibility | 10.1186/s12870-020-2248-2 |

## Limits
- All 13 records are chromosome-only. No RefSeq coordinate could be verified from the open text of these papers, so none was assigned (nothing invented). They are not used by Meta-QTL or Meta-GWAS, which need physical positions.
- The chromosome of the Tamlo-R32 deletion (SU_Li2022) is taken from Acevedo-Garcia 2017 (TaMLO-B1 on 4B); the abstract of Li 2022 does not state it (flagged in the record note).
- Candidates waiting for the papers (open full text not available, so chromosome and gene ID could not be verified): TaPsIPK1 (Wang et al. 2022, Cell, doi 10.1016/j.cell.2022.06.027), TaEDR1 (Zhang et al. 2017, Plant J, doi 10.1111/tpj.13599), TaRsfS (Li et al. 2025, Plant Cell Environ, doi 10.1111/pce.15172).
- The open review "Beyond Resistance Genes: Silencing Susceptibility" (IJMS 2026, PMC13073710) lists more S-gene candidates and can be used as a checklist once the primary papers are supplied.

## Owner's table (26 Dec 2026, night): details for the 12 genes whose papers could not be downloaded
Source: `owner_table/Wheat_Related_Genes_Database-v2.xlsx` (one sheet, 12 genes; copy kept here, converted to `owner_table/owner_table.json`). Columns of the table: gene, miRNA (predicted), disease/trait, pathogen effector, chromosome, position, evidence, candidate gene, copies to disrupt, resistance source, country, records, publisher, reference and DOI. miRNA and position are "not reported" or "not available" for all 12 rows, so only the other columns were used.
- Checks: the 12 DOIs were resolved against Crossref (title, first author, year, journal, volume, pages). Eleven match their paper. The DOI given for Mds-1 (10.1038/ncomms2550) is a paper on muscular dystrophy; the atlas keeps the correct DOI 10.1038/ncomms3070 (Liu et al. 2013, Nat Commun 4:2070). The TaMP paper has an Author Correction (10.1038/s41477-026-02480-9), noted in the record. Countries were compared with the author affiliations in Europe PMC: they agree for all genes where Europe PMC lists affiliations. "Switzerland" for TaS3 rests on a Zurich co-author name only (not confirmed), and the table's "Pakistan / International" for TaLr34 is stored as Pakistan (the study was done at NIBGE and AARI; the other co-author affiliation is KAUST).
- New record fields (shown in the Susceptibility genes table, Details and CSV): `effector` (Pathogen effector), `donor` (Resistance source), `country` (Country), `copies` (number of copies to disrupt, used where no gene model is known), `product` (gene product, from the table's Candidate gene column). `donor` and `country` are the fields the page already reads for the Sensitivity genes table; `effector`, `copies` and `product` were added to the rare fields of `fast/rare.json` (`RARE` in `build_core.py`). Values written "Not specified" or "Not stated" in the table are left blank.
- Values applied (generator `batch2/add_susceptibility_genes_batch2.py`, dictionary `OWN`): Mds-1 (country USA; no effector or resistance source stated); TaHRC Su 2019 (chromosome 3B, one copy, Sumai 3 and Fhb1-bearing lines, USA); TaLr34 (chromosome 7D, one copy, Galaxy-13 CRISPR-edited lines, Pakistan); TaNAC35 (split into the three copies 7A, 7B, 7D with ids SU-0114, SU-0156, SU-0157; Thatcher + Lr14b, China); TaS3 (common wheat, China and Switzerland); TaCAMTA4 Wang 2019 (VIGS silenced lines, China); TaMCA1 and TaClpS1 (all three copies; China); TaCDPK27 (China); TaSDN1 (effector: viral virulence protein, edited wheat lines, China); TaHA2 (effector PstCFEM2, China). Chromosomes of TaHRC, TaLr34 and TaNAC35 come from the table only (the abstracts give none); these records are chromosome-only and their curation text says so.
- TaMP was added from the table as two records (SU-0154 stripe rust, SU-0155 leaf rust), grade C: the abstract says TaMP raises susceptibility (a Pst secreted protease drives its relocalization from the plasma membrane to chloroplasts), and the table lists overexpression and TaMP-KO lines, but neither says that the TaMP-KO lines are more resistant. The abstract names stripe rust only; leaf rust is from the table. No chromosome is given. Its status reads "Reported" until the paper is read.
- Not used: the table's disease "Salt stress" for TaCDPK27 (the susceptibility record is for powdery mildew only), the 3A/3B/3D TaClpS1H homologs (already described in the TaClpS1 note), and the table's evidence-method phrases (the records already carry the evidence from the abstract). None of the 12 papers was read in full, so all details are as the table gives them.
- Record ids stay stable: the generator now matches old and new records by name, source and disease and falls back to the current name, so run it on the current `web/seed_mg05.json`. 157 susceptibility records (4 more: TaMP x2, TaNAC35 x2 new copies), 160,333 records in the atlas.
- Page: the Susceptibility genes table now has the columns Pathogen effector, Resistance source and Country as in the Sensitivity genes table; the CSV adds pathogen_effector, gene_product, resistance_source and country_of_study; the first-column rule that makes long first cells wrap (`firstcol-js`) no longer counts hidden text, and the first column of this table may wrap, so the table fits the page width (1300 px) without sideways scrolling. The same width check on the other four tables of the explorer: no overflow.
- Rebuild and checks: bundles rebuilt (160,333 records); page loaded from the bundles equals the page loaded from the seed files (0 mismatches over 160,333 records); headless test: 65 susceptibility genes from 157 records, no page errors.

## Tools and versions (accessed 26 Dec 2026)
Python 3.13.18; Playwright for Python 1.63.0 with Chromium 158.0.8127.88 (page tests and bundle dump); Crossref REST API; NCBI E-utilities (PubMed, PMC, Gene); Ensembl REST; Europe PMC; git 2.43.0.

# Batch 2 (26 Dec 2026): owner's list of susceptibility genes, searched in the literature

Owner's request: add the susceptibility genes of the pasted list (powdery mildew, the three rusts, Fusarium head blight, viruses and
other pests), searching the literature online, and give a reference list for the papers still needed.

## What was done
- Literature search: NCBI E-utilities (PubMed esearch, esummary, efetch; PMC efetch for open full texts), Europe PMC REST, OpenAlex, and the
  open review Waites et al. 2025 (Front Genome Ed, PMC11893844) for the virus genes. One primary paper per gene and disease was chosen (`batch2/picks.py`).
  Abstracts and open full texts were read (`batch2/fetch_picks.py` -> `picks_data.json`); every evidence sentence in the records comes from them.
- Citations: all 66 DOIs resolved and compared with Crossref (`batch2/crossref_check_batch2.py` -> `crossref_meta_batch2.json`).
- `batch2/add_susceptibility_genes_batch2.py` creates `web/seed_mg05.json` (118 records, `SU-0014` to `SU-0131`), 61 `PA_SU_*` entries in `seed_ab01.json`,
  registers the seed file and extends `suBase` (copy suffix needs a hyphen or space and may be `-4A`, `-2D`; gene names ending in D1 or A1 are kept) and
  `suStatus` (loss-of-function wording) in `web/index.html`.
- Grade A = knockout, CRISPR, TILLING, deletion or edited mutant shown to give resistance in wheat (37 records); B = knockdown only, by VIGS, RNAi or transient silencing (79);
  C = reported as a susceptibility factor with no loss-of-function test seen (2: tae-miR397 by overexpression, TaHRC Plant Physiol 2022 highlight only).
- Positions: 45 records name the IWGSC gene model (TraesCS..02G) and a chromosome that agrees with it, so they sit at that gene model (RefSeq v1.0 from the v1.1 gene cache, RefSeq v2.1 converted,
  the 13 cultivar assemblies by `curation/pangenome_anchors_dec2026/relift.py`). 36 records have a chromosome from the paper only; 37 have no chromosome because the paper (or its abstract) gives none. Nothing was inferred.
- Bundles rebuilt with `curation/fastload_dec2026/build_core.py` from a seed-file dump (160,307 records); headless page test: Major genes explorer shows 64 susceptibility genes from 131 records
  (batch 1 and 2) and still 17 sensitivity genes from 36 records; Meta-QTL pane loads; no page errors.

## Genes in the list not added as records
| Gene | Reason |
|---|---|
| TaDAD2 | Wang et al. 2011 (MPMI): knockdown enhanced susceptibility to an avirulent race, the opposite direction |
| TaMP | Yang et al. 2026 (Nat Plants): the abstract shows no loss-of-function test that raises resistance |
| TaEMB3003 | Li et al. 2026 (J Agric Food Chem): effector-targeted enzyme; the abstract shows no silencing result that raises resistance |
| TaMLO, TaCIPK14, TaSTP13 | already in the atlas from batch 1 |
| TaNAC21/22 (leaf rust) | the leaf rust paper (Guo et al. 2026) is about a downstream module, not a loss-of-function test of the gene; the stripe rust record is in the atlas |

## Corrections and notes
TaELP2 (Li et al. 2026, mpp.70225) has a published Correction (10.1111/mpp.70262); TaTIR1 (Su et al. 2021) has a Correction (10.1111/jipb.13870); both are flagged in the record notes.
Reference list for the papers that would settle chromosomes, gene IDs or missing evidence: `batch2/remaining_papers.csv` and `batch2/remaining_papers.bib`.

## Tools and versions (accessed 26 Dec 2026)
Python 3.13.18; Playwright for Python 1.63.0 with Chromium 158.0.8127.88; NCBI E-utilities; Europe PMC REST; Crossref REST; OpenAlex; git 2.43.0.

# Batch 2, stage 2 (26 Dec 2026, evening): full texts of the papers the owner downloaded

Owner's request: some of the susceptibility gene papers were downloaded (PDF, with supplementary files); update every related section of the atlas.

## What was read
- 43 papers and 14 supplementary files (Word and Excel) in `Downloads/WheatBase/Susceptibility_Genes_Papers`. The text was extracted on the owner's Mac (Python 3.10.12, poppler pdftotext 22.02.0,
  pypdf 7.2.0, openpyxl 3.1.5, python-docx 1.2.0) and read in the workspace (Python 3.13.18, poppler pdftotext 24.02.0, LibreOffice 24.2.7.2 for converted office files).
- Every record of those papers was compared with the full text: gene name and copy, chromosome, IWGSC gene model, evidence sentence and grade. A chromosome or gene ID was added only where the text of the paper ties
  the named gene to it (a chromosome that comes from the gene name itself, as for Ta7ANPR1, is allowed and says so in the record note). Records stay without a chromosome when the paper gives none.
  A gene model is used for placement only when it is an IWGSC v1.1 high-confidence gene on the chromosome the paper states; low-confidence or v1.0 (01G) IDs are written in the note and the record stays chromosome-only.
- `batch2/add_susceptibility_genes_batch2.py` was extended and re-run. Record IDs are stable: the first copy of a split gene keeps its old ID, the other copies are new (`SU-0132` to `SU-0153`).
  The run prints "ids kept 118, new ids 22, old ids no longer used []". Batch 2 is now 140 records (`SU-0014` to `SU-0153`); with batch 1 the atlas holds 153 susceptibility gene records.
- The record count in each `PA_SU_*` paper entry note is refreshed by the same script (`web/seed_ab01.json`, and `web/fast/papers.json` for the page).

## Changes by gene
| Change | Genes |
|---|---|
| One record per sub-genome copy (was one record for the gene) | TaEDR1 (1A, 1B, 1D); TaRsfS (5A, 5B, 5D; powdery mildew and stripe rust); TaPsIPK1 (6A, 6B, 6D); TaWRKY19 (2A, 2B grade A, 2D grade B); TaWRKY27 (3A, 3B, 3D); TaSTP3 (2A, 2B, 2D); TaSTP6 (2A, 2B, 2D); TaCSN5 stripe rust (2A, 2B, 2D); TaNFXL1 (7A, 7B, 7D); TaPDIL5-1 (4A, 4B, 4D) |
| Placed at the gene model named in the paper | TaPsbP4A-1 (TraesCS4A02G101500); TaWRKY27 (3A, 3B, 3D); TaSTP3 (2A, 2B, 2D); TaSTP6 (2A, 2B); TaTGA13 (TraesCS3A02G190700); TaCSN5 stripe rust (2A, 2D); TaCAMTA4, Sun et al. 2024 (TraesCS3A02G433300, the v1.1 gene of the paper's v2.1 ID TraesCS3A03G1007300); TaeIF4E (3A, 3B, 3D); TaPDIL5-1 (4A, 4B, 4D); TaVQ22 (TraesCS7D02G329300) |
| Chromosome added, no placement | TaMDAR6 (7D); TaTIR1 (1A); TaNFXL1 (7A, 7B, 7D); TaSTP6-2D and TaCSN5-2B (paper gives only a low-confidence model, written in the note) |
| Grade changed | TaTGA13 B to A: a Kronos TILLING mutant (stop gained, 3A) was tested in addition to VIGS and the authors state the mutant phenotype; the figure itself was not in the text read |
| Renamed | the three leaf rust TaCSN5 records are now `TaCSN5-2A`, `-2B`, `-2D` (were "TaCSN5 (2A homeologue)" and so on) |
| Evidence rewritten | TaPDIL5-1: four homozygous triple mutants (aabbdd-1 to -4, cv. Fielder) stayed green after WYMV inoculation and were also resistant to Chinese wheat mosaic virus |
| Checked against the text, no change | TaMED25, TaHDT701, TaADF3, TaRBP1, TaRac6, TaPP2Ac, TaMYC4-1B, Ta7ANPR1, TaBln1 |
| Paper gives no chromosome or ID, record unchanged | TaPOD70, TaMDHAR4, TaLSD1, TaNAC1, TaNAC30, TaRop10, TaNAC21/22 (stripe rust), TaHRC (Chen 2022; the supplement of He 2024 gave no match), TaIMP-alpha, TaGW2 (TaGW2-6A was used in the assays, but the RNAi target is not tied to a chromosome) |
| Read, still not added | TaDAD2 (Wang 2011, opposite direction), TaEMB3003 (Li 2026, no silencing or mutant result that raises resistance), TaNAC21/22 for leaf rust (Guo 2026, downstream module only) |

Totals after the update (`web/seed_mg05.json`): 140 records; grade A 51, B 87, C 2; 120 with a chromosome; 65 placed at a gene model (RefSeq v1.0 and v2.1, and the 13 cultivar assemblies by `curation/pangenome_anchors_dec2026/relift.py`).

## Rebuild and checks
- `web/fast/` rebuilt with `curation/fastload_dec2026/build_core.py` from a seed-file dump: 160,329 records (22 more than before).
- The page loaded from the new bundles and the page loaded from the seed files give the same 160,329 records (compared field by field through a hash of every record, all 13 cultivar assemblies loaded; 0 mismatches).
  The two internal fields the bundles never carried (the default `trait_kind` label "named" and underscore diagnostic fields such as `_disease_was`) are left out of that comparison.
- Headless page test: 153 susceptibility gene records (Powdery mildew 51, Stripe rust 71, Stem rust 5, Leaf rust 8, Fusarium head blight 6, Wheat yellow mosaic virus 6, Barley yellow dwarf virus 2, Sharp eyespot 3, Hessian fly 1);
  the Major genes explorer shows 64 susceptibility genes from 153 records (copies grouped); the trait menu lists the four new virus and pest traits; Meta-QTL 975 regions; Meta-GWAS 1,628 regions; no page errors.

## Rename and new table columns (26 Dec 2026, evening)
Owner's request: name the section "Susceptibility genes" (not "Susceptibility related genes") and give its table the same caption row as the Sensitivity genes table.
- Every user-visible "Susceptibility related gene(s)" in `web/index.html`, the record text in `seed_mg04.json`, `seed_mg05.json`, the `PA_SU_*` notes in `seed_ab01.json` and the generator scripts now reads "Susceptibility gene(s)". The pane heading is "Susceptibility genes" and the button "List susceptibility genes".
- `runSU()` was rewritten. Columns: Gene, miRNA (predicted), Disease/Trait, Chr, Position (v2.1, Mb), Evidence, Candidate gene, Copies to disrupt, Records, Details. The miRNA (predicted) column is the one the page adds to every gene table; the Gene cell carries the candidate gene IDs in hidden text so the column is filled for genes that have a gene model.
- Main record of a gene: the one with a position, then the highest evidence grade. The position is the RefSeq v2.1 value of that record (a position or interval in Mb); when the gene lies on several chromosomes the chromosome is given in brackets. Candidate gene IDs come only from the record's `marker` field when it is a TraesCS gene ID, never from free-text notes. Copies to disrupt is the gene plus its homoeologs found by `homoeologs()`; without a gene model it is the number of sub-genome copies recorded, otherwise a dash.
- Columns of the Sensitivity genes table that are not carried over: Pathogen effector (susceptibility genes act through host processes, only 5 records mention an effector), Resistance source and Country (no donor line or country is recorded for susceptibility records, so the columns would be empty). The former Source column is still in the CSV (`WheatBase_susceptibility_genes.csv`) and in the Details view. Adding resistance source and country would need new curation of the cultivar background and trial country in each paper. Superseded the same night: see the section 'Owner's table (26 Dec 2026, night)' below, which adds the three columns.
- Bundles were rebuilt after the rename (160,329 records); the page loaded from the bundles equals the page loaded from the seed files (0 mismatches over 160,329 records); headless test of the new table: 64 genes from 153 records, 25 genes with a candidate gene ID and a position, Details and CSV work, no page errors.

## Papers still to download
`batch2/remaining_papers.csv` and `.bib` were regenerated on 30 Dec 2026 (46 papers; see "Stage 4" below for the six that were downloaded that day) and again on 31 Dec 2026 (see "Stage 5": the five paywalled papers were then saved by the owner from the university network and read in full).
One paper of the Susceptibility genes list is still without a full text: TaHA2 (Zhang 2026, Plant Cell; its record SU says it was not read in full). All others have been read. The supplements of TaHRC (Su 2019), TaMCA1 and TaClpS1 were downloaded and read on 31 Dec 2026 (stage 5c); TaCDPK27 has no supplement at all, and the TaMP supplement was read on 31 Dec 2026 (stage 5b), except its Supplementary Figures. Two downloads are damaged or duplicated: `Data_Sheet_1.docx` of Nyamesorto 2022 is a truncated download
(its text was recovered), and the supplement of Sun 2024 was saved eight times.

## Stage 4 (30 Dec 2026): six more papers read in full
The owner asked for the 11 empty folders of `Susceptibility_Genes_Papers` to be filled. Six open-access papers were downloaded with the built-in browser of the Claude desktop app, each checked against its title and DOI on the first page, and read in full
(text extracted with pdftotext; supplements read where they came with the paper):
Hao 2016 (TaMCA1), Yang 2020 (TaClpS1), Yue 2023 (TaCDPK27), Wang 2019 (TaCAMTA4, main text and supplementary datasets), Liu 2013 (Mds-1, main text and supplementary information), Jin 2022 (TaSDN1, main text and Appendix S1).
The stage-2 rules apply unchanged: a chromosome or gene ID is added only where the text ties the named gene to it, and a gene model is used for placement only when it is an IWGSC v1.1 high-confidence gene on the chromosome the paper states.

| Gene (paper) | Result of the full-text comparison | Change |
|---|---|---|
| TaSDN1 (Jin 2022) | The Methods list the wheat homoeologs as TaSDN1-A TraesCS2A02G510900, TaSDN1-B TraesCS2B02G538900 and TaSDN1-D TraesCS2D02G512200. The sgRNA targeted all three, but only a D mutant (Dd, then dd) was recovered from 273 T0 plants, so only the D copy has a mutant phenotype | SU-0126 (D homoeolog) now has chromosome 2D and is placed at TraesCS2D02G512200 (v1.0, v2.1, 13 cultivars); the A and B gene models are given in the note; no A or B record (no mutant of those copies in the paper); note adds the higher grain yield of TaSDN1-dd under BYDV |
| Mds-1 (Liu 2013) | Mds-1 maps to the distal region of 3AS; the B and D homoeologs (HB, 3BS contig 3BS_10441917; HD, distal 41% of 3DS, contig 3DS_2601138) are mapped too. Ditelosomic lines lacking one copy stay susceptible, so each homoeolog can confer susceptibility; no gene model | Split into three copies: SU-0131 renamed "Mds-1 (3A copy)" (id kept), new SU-0158 (3B copy) and SU-0159 (3D copy), grade B, chromosome-only; the notes say that the evidence for 3B and 3D is the ditelosomic and expression result plus the RNAi construct that also lowered the related transcripts |
| TaClpS1 (Yang 2020) | Six AtClpS1 homologs on 2A, 2B, 2D, 3A, 3B, 3D; the study covers 2A, 2B, 2D (the 3A, 3B, 3D homologs, TaClpS1H, fall outside the group); the two VIGS fragments target all three copies; only TraesCS2A02G022700 (and TraesCS1B02G191200.1 for TaHEMA1, another gene) is given | Records unchanged (2A placed, 2B and 2D chromosome-only); notes say all three copies were silenced together and that no 2B or 2D model is given |
| TaMCA1 (Hao 2016) | Three copies on 1A, 1B, 1D by alignment with the Chinese Spring genome; GenBank KU958719 (Suwon 11); no gene models | Records unchanged; GenBank accession added to the notes |
| TaCAMTA4 (Wang 2019) | The gene was obtained by RACE (GenBank KC686696); neither the text nor the supplementary datasets give a chromosome or a gene model | Record SU-0115 unchanged (no chromosome); note says so |
| TaCDPK27 (Yue 2023) | No chromosome, gene model or accession in the main text; the additional files were not downloaded | Record SU-0035 unchanged (no chromosome); note says so |

Totals after stage 4 (`web/seed_mg05.json`): 146 batch-2 records (144 kept ids, 2 new), with batch 1 159 susceptibility gene records (`SU-0001` to `SU-0159`); grade A 51, B 91, C 4 in batch 2; 128 with a chromosome; 66 placed at a gene model.
Notes of the six papers' other records no longer say "the paper was not read in full"; they say which parts were read on 30 Dec 2026. Run: `python3 -I batch2/add_susceptibility_genes_batch2.py` ("ids kept 144, new ids 2, old ids no longer used []"), then `batch2/make_reference_list.py`.
Tools and versions: poppler pdftotext 24.02.0 and Python 3.13.18 (workspace); downloads made with the built-in browser of the Claude desktop app; Crossref DOI checks as before.

## Stage 5 (31 Dec 2026): the five paywalled papers read in full
The five papers that the built-in browser could not open (publisher paywall; a test from the owner's Mac shell also reached only the "preview of subscription content" page, so no access was forced) were saved by the owner from a computer with RGU access into `Downloads`
and copied into their folders of `Susceptibility_Genes_Papers`. Each PDF was checked against its title and DOI and read in full (text extracted with pdftotext; the main text and Methods were read; no Supplementary Information came with them).
The stage-2 rules apply unchanged: a chromosome or gene ID is added only where the text ties the named gene to it, and a gene model is used for placement only when it is an IWGSC v1.1 high-confidence gene on the chromosome the paper states.

| Gene (paper) | Result of the full-text comparison | Change |
|---|---|---|
| TaMP (Yang 2026, Nat Plants) | CRISPR-Cas9 inactivation of TaMP-7A in Fielder gave two frameshift lines (TaMP-KO#L3, #L11): stripe rust (race CYR34) fungal biomass about 55% of Fielder at 5 dpi, more ROS at 24 and 48 hpi; leaf rust (race PKTS) biomass 55% to 70% lower at 8 dpi; no change with powdery mildew (isolate E09) or Fusarium graminearum; the text says only one copy of TaMP is present in many wheat genomes; the main text gives no gene model | SU-0154 (stripe rust) and SU-0155 (leaf rust): grade C to A, chromosome 7A; evidence text rewritten per disease; the old caveat "leaf rust only from the owner's table" and "grade stays C" removed; later the same day the supplement gave the gene model (see "Stage 5b" below) |
| TaLr34 (Javaid 2025, Funct Integr Genomics) | One guide RNA in conserved exon 11; 21 transformed T0 plants, five edited (23.8%): three with 3-bp deletions in both the A and the D copy (very resistant; loss of Phe546), two with a 1-bp deletion in the A copy (moderately resistant); T1 to T4 field and glasshouse tests; the text names TaLr34-A TraesCS4A02G384800 and TaLr34-D TraesCS7D02G080300; both are high-confidence v1.1 genes on 4A and 7D | Split into two copies: SU-0110 renamed "TaLr34 (7D copy)" (id kept; placed at TraesCS7D02G080300 in v1.0, v2.1 and the 13 cultivars) and new SU-0160 "TaLr34 (4A copy)" (placed at TraesCS4A02G384800); grade A for both; copies field 2; the note says that the D copy was edited only together with the A copy |
| TaNAC35 (Zhang 2021, Mol Genet Genomics) | Unigene12520, ORF 1,164 bp (387 aa), three copies on 7A, 7B and 7D by BLAST against IWGSC RefSeq v1.0, no gene models; BSMV-VIGS with a 250-bp 3' fragment lowered the transcript by 34%, 71% and 68% at 24, 48 and 120 hpi; effect on each copy not tested | SU-0114, SU-0156, SU-0157 unchanged in grade (B) and chromosome (now from the paper, not only the owner's table); notes extended |
| TaHRC (Su 2019, Nat Genet) | Fhb1 on 3BS (contig Ctg0954b of Chinese Spring); TaHRC-S 2,650 bp (GenBank MK450309), TaHRC-R 2,041 bp (MK450312); A and D homoeologs more than 94% and 93% identical, TaHRC-S expressed from the B genome only; RNAi (three of ten events with the construct) and CRISPR-Cas9 (19 positive T0 lines; 9427-Mut and 17149-Mut, 1-bp insertions) lowered FHB severity in Bobwhite; no TraesCS ID | SU-0118 unchanged in grade (A) and chromosome (3B, now from the text, not only the owner's table); note extended |
| TaS3 (Li 2013, Plant Cell Rep) | No chromosome and no gene model; GenBank ESTs BG909123 (probe set Ta.611.1.A1_at) and CD873617; 5'RACE gave a 2,277-bp sequence (ORF 381 aa); transient RNAi lowered the relative penetration efficiency to 81.8 ± 3.6% (P = 0.002) and transient overexpression raised it to 114.3 ± 3.1% (P = 0.005) | SU-0015 unchanged (no chromosome, grade B because the assays are transient); note extended with the numbers and accessions |

Totals after stage 5b (`web/seed_mg05.json`): 147 batch-2 records (146 kept ids, 1 new), with batch 1 160 susceptibility gene records (`SU-0001` to `SU-0160`); grade A 54, B 91, C 2 in batch 2 (the two remaining C records are tae-miR397, SU-0049, and TaHRC of Chen 2022, SU-0119); 131 with a chromosome; 70 placed at a gene model; 61 chromosome-only; 16 with no chromosome.
Notes of the five papers' records no longer say "the paper was not read in full"; they say which parts were read on 31 Dec 2026. The `PA_SU_Javaid2025` entry now counts 2 records. `batch2/remaining_papers.csv` and `.bib` now list 45 papers (TaLr34 dropped out because both copies are placed; TaHRC, TaMP, TaNAC35 and TaS3 moved to priority 2: read in full, but a gene model ID would have to come from supplementary data or a primer table).
Run: `python3 -I batch2/add_susceptibility_genes_batch2.py` ("ids kept 146, new ids 1, old ids no longer used []"; the second run after small wording edits printed "ids kept 147, new ids 0"), then `batch2/make_reference_list.py`.
Tools and versions: poppler pdftotext 24.02.0 and Python 3.13.18 (workspace); the PDFs were saved by the owner; Crossref DOI checks as before.

## Stage 5b (31 Dec 2026): supplement of TaMP
The owner saved the Supplementary files of Yang 2026 (Nat Plants; `41477_2026_2324_MOESM2` to `MOESM7`; copied to `Yang_et_al._2026_10.1038_s41477-026-02324-6/supplementary/`). MOESM2 is the Reporting Summary only (7 pages of images, read by OCR with tesseract); the Supplementary Figures (MOESM1 would be the Supplementary Information) and the Source Data were not part of the download.
Supplementary Data 1 and 2 list yeast two-hybrid targets, Supplementary Data 3 the gene sequences used in the study, Supplementary Data 4 the recombinant DNA constructs, Supplementary Data 5 the primers.

| Gene (paper) | Result | Change |
|---|---|---|
| TaMP (Yang 2026) | Supplementary Data 3 gives the TaMP gene as TraesCS7A02G074800; it is a high-confidence IWGSC v1.1 gene on 7A (RefSeq v1.0 40.44 Mb), which agrees with the main text (copy inactivated by CRISPR-Cas9 named TaMP-7A). The same table gives TaClpS1 as TraesCS2D02G023900 (not applied: the TaClpS1 records come from Yang 2020), TaGluTR as TraesCS1A02G173100, and other genes of the study | SU-0154 and SU-0155 are placed at TraesCS7A02G074800 (RefSeq v1.0, v2.1 and the 13 cultivar assemblies); the note names the table; the "read in full" sentence lists the supplement files that were read |

The supplement of TaCDPK27 (Yue 2023, BMC Plant Biol) does not exist: the owner checked the article page and it lists no additional files, so the record SU-0035 (no chromosome, no gene model) cannot be improved from that paper.
Totals: placed at a gene model 70 (was 68), chromosome-only 61 (was 63). Tools and versions: openpyxl 3.1.5, poppler pdftotext/pdfimages 24.02.0 and tesseract 5.3.4 (workspace); Python 3.13.18.

## Stage 5c (31 Dec 2026): supplements of TaHRC, TaMCA1 and TaClpS1
The owner asked for the three missing supplements to be downloaded with the built-in browser of the Claude desktop app on the Mac. All 11 files came from the publishers' own article pages and were copied to the `supplementary/` folder of each paper's folder in `Susceptibility_Genes_Papers`, then read (openpyxl 3.1.5, poppler pdftotext 24.02.0, LibreOffice 24.2.7.2 for the .doc file; Python 3.13.18).

| Gene (paper) | Files | Result | Change |
|---|---|---|---|
| TaHRC (Su 2019, Nat Genet) | Supplementary Information PDF (13 pages, Supplementary Figs. 1 to 11) and Supplementary Tables 1 to 6 (`41588_2019_425_MOESM1`, `MOESM3` to `MOESM8`) | No IWGSC TraesCS gene ID. Supplementary Table 2 lists the Fhb1-region genes by GenBank CDS and names the histidine-rich calcium-binding protein gene as CBH32655.1 (candidate gene 8, contig Ctg0954b of Chinese Spring, complement 2,460,534..2,461,316). Supplementary Table 3 places CBH32655.1 at 27,565,557 to 27,566,430 on the "3B reference of Chinese Spring" (position and gene ID taken from the Ensembl Plants BLAST page; the assembly version is not stated). | Supplement gives no v1.1 ID and the assembly of its position is unnamed, so the gene was found by BLAST (below): SU-0118 is now placed at TraesCS3B02G019900. |
| TaMCA1 (Hao 2016, Sci Rep) | Supplementary Information (.doc; Supplementary Figs. 1 to 3 and the primer table) | Alignment, phylogeny, activity assay and primers only; no gene ID. | Records unchanged. |
| TaClpS1 (Yang 2020, BMC Plant Biol) | Additional files 1 to 3 (Fig. S1 VIGS fragments, Fig. S2 TaHEMA1 phylogeny and yeast two-hybrid, Table S1 primers) | No gene ID. | Records unchanged. |

### BLAST of TaHRC-S (31 Dec 2026)
The owner asked for the gene to be found by BLAST. The sequence of the paper's own clone TaHRC-S (GenBank MK450309.1, 2,650 bp, haplotype Clark; the sequence in Supplementary Fig. 4 is an image, so the GenBank record was read from the NCBI nucleotide page) was submitted in the built-in browser of the Claude desktop app to Ensembl BLAST (Ensembl release 2026-07, program blastn, sensitivity Normal, database Transcripts, genome Triticum aestivum IWGSC = Chinese Spring IWGSC RefSeq v1.0, assembly GCA_900519105.1; submission f-ENFbr_XPPBCWgAIXcJNw, 31 Dec 2026 12:43 GMT; the page does not show the BLAST+ version). The two ambiguity codes (R) of the GenBank record were submitted as they stand.

| Hit | Identity | Alignment length | Query range |
|---|---|---|---|
| TraesCS3B02G019900.1 | 98.9% | 850 bp | 1753 to 2602 |
| TraesCS3B02G019900.1 | 88.7% | 203 bp | 1 to 182 |
| TraesCS3B02G019900.1 | 100% | 67 bp | 577 to 643 |
| TraesCS3A02G024900.1 (homoeolog) | 94.4% | 786 bp | 1817 to 2602 |
| TraesCS3D02G021200.1 (homoeolog) | 93.3% | 564 bp | 2039 to 2602 |

All other hits are short (under 90 bp) with E-values of 0.001 or more. TraesCS3B02G019900 is a high-confidence IWGSC v1.1 gene on 3B (RefSeq v1.0 8.53 Mb, RefSeq v2.1 13.64 Mb in the gene cache), which agrees with the paper (Fhb1 on 3BS; A and D homoeologs more than 94% and 93% identical). The record SU-0118 (TaHRC, Su 2019) is therefore placed at that gene in RefSeq v1.0, v2.1 and the 13 cultivar assemblies; its note and curation field say that the gene model came from this BLAST and is not named in the paper. The second TaHRC record (SU-0119, Chen 2022, grade C) was not changed, because that paper gives no chromosome. Totals after stage 5c: placed at a gene model 71 (was 70), chromosome-only 60 (was 61), no chromosome 16.

## Stage 5e (31 Dec 2026): positions for records whose paper gives a GenBank accession
The owner pointed out that the physical position of several susceptibility genes was not given. Every record whose paper names a GenBank accession (or gives a sequence) was compared with the atlas's own wheat gene sequences, in the same way as TaHRC.

Method (`batch2/map_sequences_to_genes.py`; Python 3.13.18, numpy 2.5.3, difflib from the standard library): the reference is the cached CDS of every IWGSC v1.1 high-confidence gene (`web/gb/cds_<chr>.txt`, 21 chromosomes). Each query is cut into 12-mers, looked up on both strands in every chromosome, and the top genes are re-scored by difflib.SequenceMatcher (matched bases divided by gene length, an approximate identity, not a BLAST score). The 17 sequences (`batch2/genbank_sequences_31dec2026.fasta`) were fetched as FASTA from the NCBI nucleotide pages on 31 Dec 2026 in the built-in browser of the Claude desktop app. The method was checked on MK450309.1 (TaHRC-S), which gave TraesCS3B02G019900 (99.4%; 3A 89.5%, 3D 88.6%), as the Ensembl BLAST had, and on AK331742.1 (CSN5 cDNA), which gave TraesCS2D02G505300 (100%) and TraesCS2A02G504600 (99.4%), the IDs already used in the atlas.

| Record | Accession | Gene model | Identity |
|---|---|---|---|
| TaHDT701 1A copy | MN295033.1 | TraesCS1A02G445700 | 99.7% |
| TaHDT701 1D copy | MN295035.1 | TraesCS1D02G454400 | 98.7% |
| TaPP2Ac-4D | MG461318.1 | TraesCS4D02G282100 | 100% |
| TaPP2Ac-4B | MG461318.1 | TraesCS4B02G283300 | 98.2% (only 4B hit, from the 4D cDNA) |
| TaCAMTA4 (chromosome 3A assigned by this comparison) | KC686696.1 | TraesCS3A02G433300 | 98.6% (3D 87.1%, 3B 86.1%) |
| Mds-1, 3A copy | JN162442.1 | TraesCS3A02G033900 | 99.8% (next gene 95.8%) |
| TaClpS1 2B copy | MW233893.1 | TraesCS2B02G031800 | 95.9% |
| TaClpS1 2D copy | MW233893.1 | TraesCS2D02G023900 | 94.1% (same ID as in Yang 2026 Supplementary Data 3) |
| TaMCA1 1A copy | KU958719.1 | TraesCS1A02G215600 | 99.9% |
| TaMCA1 1B copy | KU958719.1 | TraesCS1B02G229100 | 96.9% |
| TaMCA1 1D copy | KU958719.1 | TraesCS1D02G218100 | 95.2% |
| TaMDAR6 (7D) | KP201873.1 | TraesCS7D02G299500 | 98.3% (7A 99.3% and 7B 98.5% match as well; the paper's 7DL decides) |
| TaNAC35 7A copy | XM_020301342.1 | TraesCS7A02G318500 | 94.9% |
| TaNAC35 7B copy | XM_020301342.1 | TraesCS7B02G219400 | 95.0% |
| TaNAC35 7D copy | XM_020301342.1 | TraesCS7D02G315100 | 99.9% |

TaNAC35: the paper's own sequence is not deposited, so the Aegilops tauschii mRNA XM_020301342.1, which the paper cites as 96.16% identical, was used as a proxy. The three records carry a note saying so. In every placed record the note and the curation field say that the gene model was derived by comparing the GenBank sequence with the v1.1 genes and is not printed in the paper.

Not placed, because the sequences gave no gene model: TaHDT701 1B copy (MN295034.1 matches no 1B high-confidence gene; best hits 1D 93.9% and 1A 89.7%, a note was added); TaS3 (the ESTs BG909123.1 and CD873617.1 reach only about 76% against any high-confidence gene); TaBln1 (AK333112.1, OM803180.1 and OM803181.1 are short and match poorly); TaCSN5-2B (the paper's model is a low-confidence one).

Yang 2026 (TaMP paper), Supplementary Data 3: TaClpS1 TraesCS2D02G023900 is applied (see the table; the cached 2D CDS is identical to the Yang 2026 sequence). TaGluTR (TraesCS1A02G173100) is not added: that paper shows TaGluTR to be a positive regulator of stripe rust resistance (TaMP promotes its degradation), so it is a resistance gene, not a susceptibility gene. Yang 2026 also reports stable TaClpS1 RNAi and overexpression lines; no second TaClpS1 record was made from it.

Stale provenance sentences fixed: the TaClpS1 and TaMCA1 notes now say that the supplementary files were downloaded and read on 31 Dec 2026 and give no gene models; the TaHRC (Su 2019) note says the Supplementary Information and Supplementary Tables 1 to 6 were read.

TaHA2 (SU-0073, Zhang 2026, Plant Cell 38:koag021): only the abstract is open at the publisher; the full text and the Supplementary Data zip were not reachable (the publisher page stays behind a bot check in the built-in browser, which was not bypassed). The abstract names no chromosome or gene ID, so the record stays without a chromosome and its note still says the paper was not read in full.

Totals after stage 5e (160 susceptibility records): placed at a gene model 86 (batch 2 only; was 71), chromosome only 59, no chromosome 15. The 74 records still without a gene model have no gene ID or GenBank accession in their papers (TaEDR1, TaMED25, TaRsfS, TaPsIPK1, TaWRKY19, TaSTP6, TaRac6, TaRBP1, TaADF3, TaNFXL1, TaMYC4, Ta7ANPR1, TaTIR1, the TaMLO and TaMlo copies, TaCIPK14, TaSTP13 and others); they can be placed when the owner supplies IDs or sequences.

## Tools and versions (accessed 26 Dec 2026)
Python 3.13.18 (workspace) and 3.10.12 (Mac); poppler pdftotext 24.02.0 and 22.02.0; pypdf 7.2.0; openpyxl 3.1.5; python-docx 1.2.0; LibreOffice 24.2.7.2; Playwright for Python 1.63.0 with Chromium 158.0.8127.88; Crossref REST API; git 2.43.0.
numpy 2.5.3 and difflib (standard library) for the sequence comparison of stage 5e; NCBI nucleotide FASTA read in the built-in browser; Ensembl BLAST (blastn, release 2026-07).
