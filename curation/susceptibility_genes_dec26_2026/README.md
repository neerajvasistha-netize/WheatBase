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
