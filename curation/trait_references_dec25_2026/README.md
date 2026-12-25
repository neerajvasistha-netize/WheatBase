# References for every trait class, publisher-wise (25 Dec 2026, 20:18)

Owner: "several traits are generalised in drop down menu. So give me reference file for each trait also publisherwise" and
"link should be available".

`WheatBase_trait_references_by_publisher.xlsx` lists, for every trait class of the drop-down menu (687 classes, 668 with records,
160,054 records in all), the papers behind it: 6,756 trait x paper rows, 3,635 distinct papers.
Sheets: Read me, Trait summary, Trait x Paper, Papers by publisher, one sheet each for Springer Nature, Wiley, Frontiers, MDPI, Elsevier,
APS, PLOS, Canadian Science Publishing, Oxford University Press, and Other publishers.

* Every row has a link: 3,394 papers with a DOI link, 227 with a Google Scholar search link only (DOI not found), 13 personal
  communications (no paper), 1 other link.
* The links in the atlas data were checked against Crossref. For the 577 references that had no link (and 29 whose DOI was
  incomplete or unregistered) a DOI was taken from the citation text, or found by title in OpenAlex and accepted only when title, year
  and first author matched (Crossref metadata then confirmed publisher and journal). Nothing in `web/` was changed.
* Publisher = Crossref publisher of the DOI (Springer Nature covers Springer, BMC and Nature journals). Without a DOI the publisher is
  inferred from the journal named in the citation (sheet column says so); 125 papers stay "Publisher not identified".
* Generalised flag, mechanical rules, listed per class in "Why flagged": name says the trait or unit is not stated, umbrella class
  (list in `build_workbook.py`, `UMB`), name joins traits with and / or, or the records carry many different trait wordings. 25 classes
  are "Yes", 16 are "Check".

Run order (paths are absolute to the working machine): `extract_dis.py`, `build_base.py`, `cr_batch.py`, `oa_missing.py`
(its first stage reads `cache_missing.jsonl` from an earlier run if present), `oa_pass2.py`, `us_pass.py`,
`build_workbook.py <output.xlsx>`. Tools: Python 3.13.18, openpyxl, Crossref REST API, OpenAlex API (no key, generic client name).
