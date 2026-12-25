# Reference file for class "Spike and grain traits (trait not stated)" (25 Dec 2026)

Made with `../other_agronomic_reference_dec25_2026/make_reference.py` (the builder takes the class name, a file slug and an
output folder as arguments; see its header). Command used:

    python3 -I curation/other_agronomic_reference_dec25_2026/make_reference.py <dump dir> "Spike and grain traits (trait not stated)" Spike_and_grain_traits curation/spike_grain_reference_dec25_2026

The dump is the record dump of the page after the Rahim et al. (2022) update (160,004 records). No paper was re-read to make
these files; they list what the atlas stores and where in each paper the loci sit.

## Files
- `WheatBase_Spike_and_grain_traits_479_reference.xlsx`: sheets README, By paper (72 rows), Records (479 rows), Wording summary.
- `WheatBase_Spike_and_grain_traits_479_records.csv`: the Records sheet as CSV.
- `WheatBase_Spike_and_grain_traits_479_papers.bib`: Zotero import, 71 papers (title, journal, year, DOI).
- `WheatBase_Spike_and_grain_traits_479_DOIs.txt`: 71 DOIs, one per line (Zotero: Add Item by Identifier).

## Counts
- 479 records: 328 MTA, 125 QTL, 21 TG (gene-model ID only), 5 CG. Position grades A 5, B 54, C 212, D 208.
- 72 papers; 71 have a DOI link. The one without is source EX_10_1371_JOURNAL (35 records here, 123 in all classes): the atlas
  holds only the cut DOI "10.1371/journal" and the PDF name "Paper.pdf", so the paper cannot be named from the atlas alone.
- Trait description status: no wording stored 233 (41 papers), generic placeholder 209 ("Spike & grain morphology", with or
  without an environment tag, 20 papers), wording names more than one trait or none 17, abbreviation or code only 11,
  wording stored (check it names one trait) 8, table label or text fragment 1.
- Largest papers: Ahmed et al. 2024 (42, placeholder), EX_10_1371_JOURNAL (35), Mohler et al. 2016 (31, no wording),
  Rathore et al. 2026 (31, placeholder with environment tags), Lu et al. 2025 (26, no wording), Kartseva et al. 2024 (26, no wording).
- No paper appears twice as two sources in this class (checked on the DOI).

## What comes next
Each record needs ONE named trait as the paper states it (spike length, spikelet number per spike, grain length, grain width,
thousand grain weight and so on); a locus reported for several traits becomes one record per trait. This is the same work as
for Grain quality (`../grain_quality_online_dec24_2026/`): read the table or supplementary file named in "Where in the paper".
