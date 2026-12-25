# Search finds traits (25 Dec 2026)

Owner report: "Fertility restore trait is not mentioned on atlas". The trait exists ("Restorer of fertility", Hybridization section, 20 marker-trait associations from Tsunewaki et al. 2015, Theor Appl Genet, doi 10.1007/s00122-015-2467-3), but the header search and the Locus viewer search box matched only locus name, marker, note, source, citation, chromosome and class, never the trait name, so "restorer" or "fertility restoration" returned 0 records.

`apply_trait_search.py` (idempotent):
1. `filtered()` now also accepts a record when every word of the query (3+ letters; words of 7+ letters compared by their first six letters, so restoration, restorer and restore agree) occurs in the record's trait name or in the trait's synonyms (`TALIAS`: standard abbreviations and wordings only: Restorer of fertility, Male sterility and cytoplasmic male sterility (CMS, GMS), Male sterility, Female sterility). Other searches behave as before.
2. The Contribute trait box uses the same matching.
3. Header search: when a query matches no record but names traits, those traits are switched on (and the table opens), because the Locus viewer starts with one trait only.
4. Locus viewer label: "Search name, marker, gene, trait or source".

Checked 25 Dec 2026 (header search, count of "N of 160054 reports shown"): fertility restoration 20, restorer 20, CMS 4, hybrid necrosis 5, seed set 38; Tsn1 109, spot blotch 901, Fhb1 475, yield 1,418 (unchanged by the patch).

Data points to settle with the owner (not changed here): the restorer genes rfv1sp and rfv2 sit under the class "Male sterility and cytoplasmic male sterility", which names two traits (one trait per class); the 20 Tsunewaki records carry the note "Mineral / heavy metal trait", which looks wrong; few Rf loci are in the atlas.
