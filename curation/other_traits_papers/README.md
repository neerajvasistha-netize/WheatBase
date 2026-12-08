# Papers to download: wheat loci for traits other than biotic and abiotic stress (8 Dec 2026)

`WheatBase_papers_other_traits_to_download.xlsx`: 1,961 wheat mapping papers (QTL, GWAS, fine mapping/cloning, BSA) for yield,
spike/grain morphology, grain quality, grain colour, pre-harvest sprouting/dormancy, phenology, plant height, architecture, roots and
phenomics traits that are not yet in WheatBase. 790 have free full text in PubMed Central.

Built by: `pm.py` (PubMed search, one query per trait group), `fetch.py` (PubMed records), `cr.py` (Crossref search of 26 crop
journals), `filt.py` (filters and trait grouping), `build.py` (dedupe against the atlas by DOI and title), `xl.py` (workbook).
Removed: papers already in the atlas, stress and disease/insect papers, reviews, meta-QTL studies, other crops.
Google Scholar was not searched (no automated access).

## Not yet downloaded (8 Dec 2026, afternoon)
`WheatBase_papers_not_yet_downloaded.xlsx` (built by `xl2.py`): the 1,601 papers of the list that are in Zotero without a PDF (360 already downloaded), sorted by access (PMC, open access, paywalled, unknown).

PDFs are kept in one folder on the owner's Mac: ~/Downloads/WheatBase_PDFs_other_traits (all downloaded papers, scripts and logs; Other_traits merged into it and removed, 8 Dec 2026).
