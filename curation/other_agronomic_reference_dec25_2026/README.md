# Reference file for class "Other agronomic traits": the records still unresolved (25 Dec 2026)

Requested by the owner (25 Dec 2026). First built for all 8,468 records of the class; after the trait of 3,675 of them was read from the papers
(see `../other_agronomic_traits_dec25_2026/`), it was rebuilt for the 4,793 that remain. Built by `make_reference.py` from a dump of the atlas page
taken from the seed files (160,054 records).

| file | content |
|---|---|
| `WheatBase_Other_agronomic_traits_4793_reference.xlsx` | sheets README, By paper (374), Records (4,793), Wording summary (every distinct wording stored) |
| `WheatBase_Other_agronomic_traits_4793_records.csv` | the Records sheet |
| `WheatBase_Other_agronomic_traits_4793_papers.bib` | 364 papers for Zotero (title, journal, year, DOI from the atlas citation; no author field) |
| `WheatBase_Other_agronomic_traits_4793_DOIs.txt` | the same 364 DOIs, one per line, for Zotero "Add Item by Identifier" |

How the trait is described now (Trait description status): generic placeholder 2,758 (Agronomic / complex trait about 2,560; Yield-related trait,
specific trait not stated 194), no wording stored 1,007, abbreviation or code only 535, table label or text fragment 208, wording stored (check) 178,
names more than one trait or none 107. 367 of the 374 papers have a DOI link; 7 do not (cut DOI in the source id: EX_10_4141_CJPS0820,
EX_10_1016_S1016_8478_2_TXT, EX_10_1016_J_JIA_2026_0, EX_10_1371_JOURNAL; no DOI at all: EX_0661, EX_0539, EX_0546).

Findings while making it
- Two sources, `EX_AYALA_ET_AL_2002_10_1023_A_1020883414410` and `EX_0812_IDENTIFICATION_OF_QTLS_FOR_BYDV_TOLERANCE_I`, are the same paper (Ayala et al. 2002,
  Euphytica 128:249-259, doi 10.1023/A:1020883414410, checked on dx.doi.org) with the same loci. Flagged in the file; nothing was merged or removed.
- The earlier 8,468-record version of these files was replaced by this one (git history keeps it).

Why the 4,793 are still open: for most of them the paper's text gives no trait for the locus (tables with only marker, position and p-value, or the trait
codes sit in a supplementary file that is not on the owner's Mac). The Records sheet says, per record, where in the paper the locus sits, so the
missing supplement can be fetched. Tools: Python 3.13, openpyxl 3.1.5, LibreOffice recalculation (0 formula errors).
