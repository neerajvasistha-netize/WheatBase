# Loci from the owner's Gemini table extractions (8 Dec 2026)

Source: `Wheat_QTL_Extraction - Google Gemini_4.pdf` (318-page export of Gemini chats; about 139 uploaded papers, each with the
loci tables Gemini extracted). The text was split per paper and helpers converted each table row describing a mapped locus into a
structured record (`extracted/g01-g24.json`, rules in `INSTRUCTIONS.md`). `build_gem.py` turns them into atlas records
(`web/seed_gm01-02.json`, ids GM-00001...), using the same trait groups, marker placement and liftover as the abiotic set.

- Skipped: meta-QTL/hotspot tables, non-locus tables, rows without a chromosome, papers already in the atlas (matched by DOI, or by
  author, year and title for truncated references: Nouraei 2024, Fu 2024, Devate 2022, Gaur 2022, Khadka 2026, Amalova 2026 (both),
  Rustamova 2026 rainfed, Song 2025 PHS), and disease-resistance rows (the disease side is curated separately).
- Positions with no assembly stated are taken as RefSeq v1.0 (noted in each record); positions on other assemblies or given as
  cumulative genome coordinates were not used.
- Every record is marked "Gemini table extraction, not yet checked against the paper".

## Gemini_5 PDF (8 Dec 2026)
`Wheat_QTL_Extraction - Google Gemini_5.pdf` is the same 318-page export as Gemini_4 (identical text apart from the print date and
the closing note). Only papers not yet in the atlas were taken. The 30 papers that produced no records the first time were rechecked:
most are meta-QTL studies, reviews, gene-family surveys or wrong PDFs (soybean, Camellia, circRNA), or are already in the atlas.
Added as `web/seed_gm03.json` (GM-01884 to GM-01889, all unplaced: the PDF gives chromosomes but no physical positions):
- Safdar et al. 2026 New Phytologist (Watkins landraces): GPC-6D, GPC-7D, GW-1A, GW-6A (SGPH-A1 skipped: chromosome not given).
- Shorinola et al. 2017 Front Plant Sci: TaMKK3-A at Phs-A1 (4AL).
- Borjigin et al. 2020 bioRxiv: TaHKT1;5-D (4D, from marker ts12SALTY-4D).
Not added: Liu et al. 2021 Sci Rep waxy mutant (Wx-A1/B1/D1; chromosomes not given), Li et al. 2026 (trait descriptions only, no loci table).
