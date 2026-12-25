# Reference file for class "Other agronomic traits" (25 Dec 2026)

Requested by the owner (25 Dec 2026): a reference file for the records of this class, whose trait descriptions are generic. Built by
`make_reference.py` from a dump of the atlas page taken from the seed files (state after the Rahim et al. 2022 update, 160,004 records).

| file | content |
|---|---|
| `WheatBase_Other_agronomic_traits_8468_reference.xlsx` | sheets README, By paper (443), Records (8,468), Wording summary (every distinct wording stored) |
| `WheatBase_Other_agronomic_traits_8468_records.csv` | the Records sheet |
| `WheatBase_Other_agronomic_traits_8468_papers.bib` | 432 papers for Zotero (title, journal, year, DOI from the atlas citation; no author field) |
| `WheatBase_Other_agronomic_traits_8468_DOIs.txt` | the same 432 DOIs, one per line, for Zotero "Add Item by Identifier" |

How the trait is described now (Trait description status): generic placeholder 3,977 (Agronomic / complex trait 3,774; Yield-related trait,
specific trait not stated 203), no wording stored 1,669, abbreviation or code only 1,725, table label or text fragment 210, names more than
one trait or none 202, wording stored (check) 685. 436 of the 443 papers have a DOI link; 7 do not (cut DOI in the source id: EX_10_4141_CJPS0820,
EX_10_1016_S1016_8478_2_TXT, EX_10_1016_J_JIA_2026_0, EX_10_1371_JOURNAL; no DOI at all: EX_0661, EX_0539, EX_0546).

Findings while making it
- Two sources, `EX_AYALA_ET_AL_2002_10_1023_A_1020883414410` and `EX_0812_IDENTIFICATION_OF_QTLS_FOR_BYDV_TOLERANCE_I`, are the same paper (Ayala et al. 2002,
  Euphytica 128:249-259, doi 10.1023/A:1020883414410, checked on dx.doi.org) with the same loci (26 records each, 15 in this class). Three other papers
  appear as two sources (DX_WB_B18_0882 / EX_10_3724_SP_J_1006_2014_011695; DX_WB_B24_1161 / SX_DONG2025; DX_WB_B8_0358 / EX_10_1371_JOURNAL_PONE_0170941).
  Flagged in the file; nothing was merged or removed.
- Some papers in the class are disease papers (for example EX_10_1007_S00122_020_03631_Y, Fusarium head blight; its locus names carry the trait codes SEV, VRI, DON).
  The class holds records the extraction could not tie to a trait, so the trait may be a disease, not an agronomic trait.

Next step (not started): read the trait of every locus from its paper (Europe PMC / OpenAlex full text and supplements, as in
`curation/grain_quality_online_dec24_2026`), one named trait per record, then add the missing classes and update the atlas.
Tools: Python 3.13, openpyxl 3.1.5, LibreOffice recalculation (0 formula errors).
