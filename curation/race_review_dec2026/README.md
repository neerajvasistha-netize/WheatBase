# P009 race and isolate review, applied 21 Dec 2026

Source: `WheatBase_P009_review.xlsx`, supplied by the owner. A review of the race, pathotype and isolate
labels behind 240 candidate papers covering 4,102 atlas records, with the PDF page each label was read from.
239 of the 240 papers map to atlas sources (266 source entries); one maps to none.

## What was applied

**The 96 source entries whose papers the review marked "Named evidence".** Their `race` now holds the
labels the review verified, tagged by pathogen so the page can show each trait its own race. 18 entries had
no race before; 78 had one that differed. Where a previous string was replaced, it is kept in `race_prev`
on the same source entry, so nothing is lost and the change can be undone.

The review's strings are better than what was there in three ways:

* **They are per pathogen.** Navathe et al. (2023) held `MexPtr1; MexSn4` for both of its diseases; it now
  holds `Pn: MexSn4; Ptr: MexPtr1`, and the page shows MexSn4 on the Septoria nodorum blotch record and
  MexPtr1 on the tan spot record.
* **They are fuller.** Several papers gained the whole pathotype list in place of a handful, for instance
  P144 (K8_103201707078), which had the placeholder "9 Pt, 11 Pgt, and 11 Pst Australian pathotypes
  (greenhouse)" and now has all 31 pathotypes.
* **They remove labels the papers do not use.** A striking number of entries carried `Ug99` that the review
  did not find in the paper: Ceoloni et al. (2017) `Ug99` became `UK99; CBS 109956`, Zhang et al. (2011)
  `Ug99` became `09-10-2`, and Lunde et al. (2025) `PSTv-37` became a four-pathogen set. `Ug99` looks to
  have been a default that an earlier extraction reached for.

**The Hold list, 91 labels** over 44 papers, is stored as `hold.json`: the disease, the label, the paper,
the PDF page and the reason it could not be resolved, with the atlas source keys each one belongs to. The
commonest reasons are a study reusing an earlier paper's disease data, a pasted row reading "Ps" where the
organism is ambiguous between the two rusts, and methods deferred to an earlier publication. All 91 map to
atlas sources, so the next pass starts from here rather than from the PDFs.

## Six pathogen tags added to the page

The page splits a source's race string per trait using a tag prefix, and it only knew seven pathogens. The
review covers eighteen diseases, so 18 of the 90 reviewed papers would have lost their per-disease mapping
and fallen back to one undivided list, 13 of them over Septoria nodorum blotch alone. `index.html` gained
`Pn` (septoria nodorum blotch), `Bs` (spot blotch), `Mo` (wheat blast), `Fc` (fusarium crown rot),
`Tc` (common bunt) and `Xt` (bacterial leaf streak), in `RACE_TAG` and in the splitter's prefix list, with
their spelt-out forms (SNB, SB, WB, FCR, CB, BLS). After the change no reviewed multi-disease paper is left
untagged.

## What was deliberately not touched

**The 75 source entries that carry a race the review did not confirm** (42 Unconfirmed, 11 On hold, 8 Match
rejected, 4 Duplicate PDF, 3 Missing PDF, 3 Scope check, 2 Secondary source, 2 Incomplete text). The owner
has checked these and writes them by hand, so they were left exactly as they are.

Also not applied, by the owner's choice: the Gardner et al. (2025) trial labels in the `P009 Trials` sheet
(31 trials for doi 10.1007/s00122-025-04907-x), the per-record "next check" column for the 4,102 records,
and the PDF page citation for each confirmed label. All three remain in the workbook.

## Checked on the page

152,792 records, no page errors. Per-disease races resolve correctly on multi-pathogen papers. 974 source
entries now carry a race. Records still showing the ambiguity caveat: 830, all from sources outside the
reviewed set.
