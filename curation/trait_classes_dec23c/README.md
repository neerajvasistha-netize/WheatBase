# Grain quality split: GlutoPeak parameters and Hundred grain weight (23 Dec 2026)

Owner request: Wu et al. 2022 (BMC Plant Biol, doi 10.1186/s12870-022-03874-5) "for GlutoPeak parameters: resolve", and
Zhang et al. 2025 (Plant Physiol 198:kiaf154, doi 10.1093/plphys/kiaf154) "trait name given with MTAs".
Each trait class names one individual trait, so records that sat in the umbrella class "Grain quality" were moved to the
trait the source itself reports. Only `disease` changes (the earlier class is kept in `_disease_was`); `trait`, `evidence`,
notes and positions are untouched. `reclass.py` rewrites every seed copy of each record and appends the new classes to DIS.

| Class (section) | Records | Source parameter |
|---|---|---|
| GlutoPeak peak maximum time (PMT) (Quality) | 1,116 | Wu PMT 1,047; Bajgain 2021 PMT 69 |
| GlutoPeak maximum torque (BEM/MT) (Quality) | 548 | Wu BEM 517; Bajgain 2021 MT 31 (same measurement) |
| GlutoPeak torque 15 s before maximum (AM) (Quality) | 642 | Wu AM |
| GlutoPeak torque 15 s after maximum (PM) (Quality) | 531 | Wu PM |
| GlutoPeak area A1 (start to first maximum) (Quality) | 602 | Wu A1 |
| GlutoPeak area A2 (first maximum to first minimum) (Quality) | 397 | Wu A2 |
| GlutoPeak area A3 (first minimum to AM) (Quality) | 1,025 | Wu A3 |
| GlutoPeak area A4 (AM to BEM) (Quality) | 871 | Wu A4 |
| GlutoPeak area A5 (BEM to PM) (Quality) | 554 | Wu A5 |
| GlutoPeak aggregation energy (AE) (Quality) | 20 | Bajgain 2021 AE |
| Hundred grain weight (Grain) | 297 | Zhang 2025 SX_013, Table S14 'Hundred grain weight-environment1..4' |

Parameter definitions: Wu et al. 2022 Methods (PMC9585721). The Wu records are all MTAs from Table S4 (6,186 rows, one per record).
Environment 1-4 (Zhang) and environment code 17/19/20/BLUP (Wu) stay in the record's trait and evidence text, not in the class.

Result: Grain quality 14,395 -> 7,792 records. Record count unchanged (158,812). 21 Bajgain 2021 records named
'Grain protein content' are still in Grain quality (not asked for; they fit the existing class 'Grain protein content').

Rebuild: seed files -> dump with bundles off -> `curation/fastload_dec2026/build_core.py` -> headless check (counts, trait menu, Meta-GWAS run).
Usage: `python3 -I reclass.py [--apply]`
