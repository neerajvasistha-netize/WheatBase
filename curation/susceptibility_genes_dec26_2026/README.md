# Sensitivity genes and Susceptibility related genes (26 Dec 2026)

Owner's request: sensitivity and susceptibility are two different classes of gene. The Major genes explorer had one section
called "Susceptibility genes", but all of its 36 records are effector (toxin) sensitivity genes (Tsn1, Snn1 to Snn7 and their
copies, Tsc1, Tsc2). The section was split in two.

## Classes
| Class code | Section in the Major genes explorer | Meaning | Records |
|---|---|---|---|
| `SG` | Sensitivity genes | Host gene that makes the plant sensitive to a necrotrophic effector (toxin); loss of the gene gives insensitivity | 36 (unchanged) |
| `SU` | Susceptibility related genes | Host susceptibility (S) gene that helps the pathogen to infect; loss of function or knockdown raises resistance | 13 (new) |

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
- Bundles rebuilt with `curation/fastload_dec2026/build_core.py` from a seed-file dump (160,307 records); headless page test: Major genes explorer shows 64 susceptibility related genes from 131 records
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
