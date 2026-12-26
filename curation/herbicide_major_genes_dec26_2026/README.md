# Herbicide traits (26 Dec 2026)

Request: "herbicide resistance and clear field resistance trait should also include."

## New trait classes (section Herbicide, trait menu group "Herbicide resistance and tolerance")
* Clearfield (imidazolinone) herbicide resistance: Imi1 (AhasL-D1, 6D), Imi2 (AhasL-B1, 6B), Imi3 (AhasL-A1, 6A), class CG, 5 records
  (Pozniak and Hucl 2004; Pozniak et al. 2004). Positions from NCBI Gene (RefSeq v2.1), RefSeq v1.0 and the 13 cultivars by `relift.fix`.
* Metribuzin tolerance: 8 QTL of Bhoite et al. 2018 (Qcci/Qsns.uwa), 2 KASP markers of Liu et al. 2026 (H803, H912), and 9 records of Xu et al. 2020 moved from
  "Reduction in chlorophyll content", "Chlorophyll content (SPAD)" and "Other agronomic traits" (`seed_ex19.json`; physical positions as printed in the paper).
* Herbicide resistance: loci of Shi et al. 2020 (The Crop Journal 8:666-675): gHR-1B, gHR-5B, gHR-7D, qHR-1B and three marker-trait associations (seed_dx04 corrected).
* Files: `web/seed_hb01.json` (HB-0001 to HB-0019), corrections in `web/seed_ex19.json` and `web/seed_dx04.json`, `PA_` entries in `web/seed_ab01.json`; page: DIS classes, TRAIT_TREE group, search aliases.
* `add_herbicide.py` creates and corrects these files.

## Not added
* Su1 and chlorotoluron tolerance (RFLP-only mapping, no physical position).
* Zhao et al. 2026 (mesosulfuron-methyl, Theoretical and Applied Genetics): PDF not yet available; add when the owner supplies it.
* Li et al. 2008 and Bhattarai et al. 2021 (no extractable locus table), and the Xu et al. QTL on 4AS and 2DS without a physical position.

## Tools and versions
Python 3.13.18; NCBI E-utilities (Gene, PubMed); Crossref REST API; Playwright for Python 1.63.0 with Chromium 158.0.8127.88 for the page checks.
