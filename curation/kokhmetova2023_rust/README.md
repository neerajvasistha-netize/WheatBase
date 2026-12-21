# Kokhmetova et al. (2023): races, resistance stage and population (21 Dec 2026)

Front. Genet. 14:1265859, doi 10.3389/fgene.2023.1265859, "QTL mapping for seedling and adult plant
resistance to stripe and leaf rust in two winter wheat populations". 14 QTL records, auto-extracted from the
Europe PMC full text in November 2026 with a note asking for verification against the paper.

The owner supplied the Materials and Methods: the Almaly x Avocet S RILs and parents were inoculated with
*P. striiformis* 108E187 (Pst_1) and 110E191 (Pst_2) and with *P. triticina* MLTTH and TLTTR; the
Almaly x Anza RILs and parents with *P. striiformis* 108E187 (Pst_1) and 101E191 (Pst_3) and with
*P. triticina* THTTQ, TCTTR, TCPTQ and THTTR.

## The source-level race was another paper's

The source entry carried `PSTv-37; KFBJG; MCTNB; MGPSB; MHDSB; MJBJG` - North American race codes, which
this Kazakh study does not use at all, and which the page was showing on all 14 records. Replaced with the
paper's own races, tagged by pathogen so the page can split them per trait:
`Pst: 108E187 (Pst_1); 110E191 (Pst_2); 101E191 (Pst_3); Pt: MLTTH; TLTTR; THTTQ; TCTTR; TCPTQ; THTTR`.

## Per-record race, which the atlas had never used

No record anywhere in the atlas had its own `race`; the page supported the field but every record fell back
to its source. These 14 are the first to carry one, which matters here because the QTL names encode the race
and the stage:

| QTL | stage | race now stored |
|---|---|---|
| QLR-ASR-MLTTH-2A | seedling | Pt: MLTTH |
| QLR-ASR-THTTR-7A | seedling | Pt: THTTR |
| QYR-ASR-Pst2-3A | seedling | Pst: 110E191 (Pst_2) |
| QYR-ASR-Pst3-1B | seedling | Pst: 101E191 (Pst_3) |
| the 10 APR QTL | adult plant | tagged "Natural field infection (adult plant resistance; no race assigned per QTL)" |

The ASR races are an internal check that passed: every `-ASR-` QTL's race belongs to the population of the
table it came from (Table 4 = Almaly x Anza, Table 5 = Almaly x Avocet S), with no crossover.

The APR strings are tagged `Pt:` or `Pst:` so the page does not append its "the paper covers Leaf rust and
Stripe rust, and does not say which race belongs to which" caveat, which is untrue here, and so the value
renders muted as an absent race should.

`race` was not carried by the fast bundles: it is now in the builder's RARE list
(`curation/fastload_dec2026/build_core.py`), which `index.html` merges into each record, so no loader change
was needed.

## Also corrected

Every record gained a trait: "Seedling (all-stage) resistance to <pathogen>, race <X>" or "Adult plant
resistance to <pathogen>, field infection", and a note giving the population, the parents, how the stage was
scored and, for the APR QTL, which races were used for the seedling tests in that population.

The `marker` field held the flanking marker IDs and the genetic interval mashed into one string
(`100,091,105-1,151,033 94.5-98.5`). Split: the field is now `flanking markers 100,091,105 and 1,151,033`
and the note carries `Genetic interval 94.5-98.5 cM.`

## Left alone, and worth the owner's eye

* **The peak positions are still the auto-extraction's.** Each record's note says "verify against the paper",
  and the owner supplied the races, not the position table. QYR-APR-2A has no position at all.
* **Two source entries exist for the 2025 Septoria paper**, `V_Kokhmetova2025` and
  `EX_10_3389_FPLS_2025_1524912`, both with doi 10.3389/fpls.2025.1524912 and one record between them.
* The wrong race string on this source came from somewhere; other sources in the backlog of unverified
  stored races may carry the same North American codes.
