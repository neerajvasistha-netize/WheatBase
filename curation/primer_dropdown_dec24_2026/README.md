# PCR primer design drop-down (24 Dec 2026)

The Genomic tools menu entry is now **PCR primer design**. The pane opens with a "Primer design type" drop-down:

| Option | What it is | Code |
|---|---|---|
| Standard primer design | primer pairs in a pasted or loaded sequence (unchanged) | `designPCR`, `runPCR` |
| Allele-specific primer design | AS-PCR / ARMS from `up[A/G]down`, optional second mismatch (Liu et al. 2012, Plant Methods 8:34) | `designASP`, `runASP` (see `../asp_tool_dec24_2026/`) |
| KASP primer design | allele-specific primers with the standard FAM and HEX tails plus a common reverse primer | `designKASP`, `runKASP` (restored unchanged from the version before commit bc0241e) |

The CAPS enzyme finder stays its own tool.

## How it is wired
- `tp-pcr` holds the drop-down (`#ppMode`) and three sections: `#ppStd`, `#ppAsp`, `#ppKasp`. All form and result ids are unchanged.
- `ppMode(m)` shows one section. `tTab('asp')` and `tTab('kasp')` open the PCR pane in that mode, so the record buttons
  ("Allele-specific primers for ...", "KASP primers for ..."), `__toolsGo`, the assistant's `open_tool` (`allele_specific_primer`, `kasp`)
  and the search rows all land on the right option. `__toolsGo('pcr', ...)` (primers in a region) switches to Standard.
- Leaving the pane and coming back keeps the chosen mode.
- The old separate "Allele-specific primer design" menu entry and tab were removed.

## Test
`dropdown_test.py` (headless; serve `web/` on port 8767 first). Result on this change: three options present; exactly one section visible per mode;
no duplicate element ids; Standard gives 8 pairs; allele-specific gives 2 strand tables; KASP gives 2 strand panels with both tails;
48 KASP designs on random flanks (6 SNP types) all passed an independent check (3' base = allele, primer matches the flank, product 50-130 bp,
common reverse = reverse complement of the product end); the four routes (`__toolsGo` asp and kasp, `open_tool` kasp, allele_specific_primer and primer_design) open the right mode;
CAPS finder still works; no page errors.

## Notes
- KASP is a trademark of LGC; the tool only builds primers in KASP format (tail sequences as used with KASP master mixes). The KASP tool does not check homoeolog specificity.
- See also the licence notes given to the owner on 24 Dec 2026 (KEGG data in `gokegg_lite.json`, repository licence).

## Tools and versions
Python 3.13.18; Playwright for Python 1.63.0 with Chromium 158.0.8127.88; git 2.43.0.
