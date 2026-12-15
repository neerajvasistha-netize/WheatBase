# 10-paper pilot audit (owner-supplied, December 2026)

`WheatBase_Pilot_Audit_10_Papers.xlsx` is the owner's audit of ten papers read in full: 254 atlas records
checked, 112 proposed corrections, 20 unsupported attributions, 6 ambiguous records and the supplements still
missing. `audit.json` is the workbook as JSON; `apply_audit.py` is what was applied.

## Applied (31 record changes, in `web/seed_fix01.json`, listed last in the seed list)

- **Liu et al. (2021), Front. Plant Sci. 12:777494** - the six marker-trait associations were filed under
  Fusarium head blight; the paper phenotyped **Fusarium seedling blight** (its FHB data served only for a
  correlation). Trait corrected on all six, and a new DIS trait added. Two were on the wrong chromosome:
  V0278 held 1A 551.3153 Mb and is 1D (1DL) 458.9 Mb; V0911 held 3A 1.4856 Mb and is Un 32.2 Mb (Table 3).
  Confirmed independently against the paper before applying.
- **Peaks read from the papers' own tables**: R061 588.4 -> 584.4718; S94-001 632.8487 -> 669.1446;
  S94-002 420.8642 -> 450.5069; S4-072 60.0405 -> 58.768; R0660 and R0661 placed at 566.0478 and 584.4718.
- **Intervals**: S44-102 placed at 1.20-420.36 Mb (Table 1; nearly all of 1B, so chromosome-level in effect);
  Z0144 corrected from a peak of 0.277 Mb (a mis-parsed cell) to 61.89-63.11 Mb.
- **Statistics**: S26-128 PVE 0.9-1.4 -> 1.62; LOD values from Table 4 written into V0361, V1296, Z0143, Z0144
  in place of the meta-QTL default of 2.5; S44-099..102 note that the paper tabulates no numeric peak LOD.
- **Names**: V0361 QFhb.rwg-2A -> Qfhb.ndwp-2A; CJ-070 renamed with its real marker interval
  (IWB73981 - IWB65481, peak IWB10237).
- **27 source-level corrections** in `web/seed_fields.json`: country, race/isolate and panel for ten papers.
  These include two fabricated attributions the audit caught: "Ug99" on Kumar et al. (2020), whose text says
  Ug99 has not been observed in India, and "TTKSK; Ug99; 12-12" on Thapa et al. (2016), which phenotyped
  Septoria nodorum blotch only. Countries taken from reviewer affiliations (Germany, Argentina) were replaced
  by the locations in Materials and Methods.

## Not applied - `review_needed.tsv`

- **51 Disease changes marked EXPERT REVIEW REQUIRED**: records from Liu et al. (2017) BMC Plant Biology
  filed as Spot blotch, which the audit reads as **Black point** (kernel discoloration). Black point and
  foliar spot blotch are different traits scored differently, so this is the curator's call; the records are
  untouched and the atlas has no Black point trait yet.
- **Removals and merges**: R0687 (Qsnb.cur-2AS2 attributed to Navathe et al. 2023, which the audit says does
  not contain it), Z0143 (possible artifact, or merge with CJ-290), Z0144 (possible duplicate of CJ-391),
  V1102 (IWB8705 vs IWB8709), S4-072 (possible duplicate of R0267). Each record now carries a note saying so;
  nothing was deleted.
- **One correction rejected**: the replacement reference for 10.3389/fpls.2021.777494 lists co-authors
  (Zou J, Yang L, Wu H) that the Crossref record for that DOI does not have - it belongs to another paper.
  The stored citation, which matches Crossref, stands. The APS-style reference proposed for
  10.1094/PDIS-11-14-1131-RE was likewise left for checking.
- **Missing supplements** the audit lists (Kumar 2020 Tables S8-S12, Navathe 2023 Table S1) are still needed
  before those papers' remaining loci can be imported.
