# PCR primer design drop-down (24 Dec 2026)

The Genomic tools menu entry is now **PCR primer design**. The pane opens with a "Primer design type" drop-down:

| Option (menu label) | What it is | Code |
|---|---|---|
| Standard | primer pairs in a pasted or loaded sequence (unchanged) | `designPCR`, `runPCR` |
| KASP compatible | allele-specific primers with the standard FAM and HEX tails plus a common reverse primer | `designKASP`, `runKASP` (restored unchanged from the version before commit bc0241e) |
| AS-PCR compatible | AS-PCR / ARMS from `up[A/G]down`, optional second mismatch (Liu et al. 2012, Plant Methods 8:34) | `designASP`, `runASP` (see `../asp_tool_dec24_2026/`) |
| GEAR | Gel-based Endpoint Allele Recognition: two allele-specific forward primers plus one common reverse primer, with a 40-nt non-plant tail on one allele-specific primer so the alleles differ by 40 bp on a 4% agarose gel | `designGEAR`, `runGEAR` (primers from `designKASP`) |

Renamed on 24 Dec 2026 from "Standard primer design", "KASP primer design" and "Allele-specific primer design". Option values (`std`, `kasp`, `asp`) and element ids are unchanged; `gear` was added.

The CAPS enzyme finder stays its own tool.

## How it is wired
- `tp-pcr` holds the drop-down (`#ppMode`) and four sections: `#ppStd`, `#ppAsp`, `#ppKasp`, `#ppGear`. All form and result ids are unchanged.
- `ppMode(m)` shows one section. `tTab('asp')`, `tTab('kasp')` and `tTab('gear')` open the PCR pane in that mode, so the record buttons
  ("AS-PCR compatible primers for ...", "KASP compatible primers for ...", "GEAR primers for ..."), `__toolsGo`, the assistant's `open_tool` (`allele_specific_primer`, `kasp`, `gear`)
  and the search rows all land on the right option. `__toolsGo('pcr', ...)` (primers in a region) switches to Standard.
- Leaving the pane and coming back keeps the chosen mode.
- The old separate "Allele-specific primer design" menu entry and tab were removed.

## GEAR (source: Raman_et_al_Dec_2026_Revised.docx, published as Kaur et al., Plant Disease, doi 10.1094/PDIS-07-26-1350-RE, First Look)
Taken from the Methods of that paper (Gel based Endpoint Allele Recognition assay):
- SNPs with bulk frequency ratio >= 15 were converted; a 150-bp flank from Chinese Spring RefSeq v2.1 was used; primers were designed with PolyMarker.
- Two allele-specific forward primers and one common reverse primer per SNP. A 40-nt non-plant tail is added to the 5' end of the **resistant** allele-specific forward primer.
- Reaction 4.0 uL: 2.0 uL genomic DNA (5 ng/uL), 1.95 uL 2x ReadyMix Taq PCR reaction mix with MgCl2 (Sigma-Aldrich), 0.05 uL primer mix; 96-well cycler.
- Cycling: 95 C 15 min; 10 touchdown cycles of 95 C 20 s with annealing from 61 C, minus 0.6 C per cycle from cycle 2 (61.0 to 55.6 C, computed from that rule); then 30 cycles of 95 C 20 s and 55 C 60 s.
- Gel: 4% agarose, 1x TBE, 110 V for 240 min or until the dye has run about three quarters of the gel; 100-bp ladder.
- Heterozygote caution in the paper's Results: two markers resolved only 4 and 1 heterozygotes among 110 F2 plants (68:4:38 and 57:1:52).

What the tool does: designs the primers with `designKASP` (3' base = allele, common reverse, untailed product 50-130 bp, Tm from SantaLucia 1998), puts the tail on the primer of the allele chosen in "Tailed allele" (default: first allele in the brackets), and lists the expected bands per genotype (untailed product S bp, tailed product S + tail length bp, heterozygote both).

Not in the manuscript file, so not invented here:
- **The 40-nt tail sequence.** The Methods point to "Table 1" for it, but in the file supplied Table 1 is the RNA-seq read table and the primer table is absent. The page has a Tail box (A, C, G, T only); empty it shows `[40-nt tail]` and uses 40 nt for the band sizes. Set a default once the sequence is known.
- Primer mix concentrations, the annealing time of the touchdown cycles, and the allowed product-size range (the 50-130 bp range is this tool's own).
- The bioRxiv preprint of the same work (10.1101/2025.04.12.648525) describes a 20-nt tail and a 3% gel with KASP mix; the revised manuscript (40 nt, 4%) was followed. The publisher page could not be fetched from here, so the published table was not seen.
- Primers come from this page's own code, not PolyMarker; homoeolog specificity is not checked (stated on the page).

## Test
`dropdown_test.py` (headless; serve `web/` on port 8767 first). Result on this change: four options present with the new labels; exactly one section visible per mode;
no duplicate element ids; Standard gives 8 pairs; allele-specific gives 2 strand tables; KASP gives 2 strand panels with both tails;
48 KASP designs on random flanks (6 SNP types) all passed an independent check (3' base = allele, primer matches the flank, product 50-130 bp,
common reverse = reverse complement of the product end); the four routes (`__toolsGo` asp and kasp, `open_tool` kasp, allele_specific_primer and primer_design) open the right mode;
GEAR: 72 designs on random flanks (6 SNP types, tail on either allele) passed the same independent check, the tail went to the chosen allele, band sizes shown were S, S+40 and both, a 30-nt tail gave S+30, a tail with a non-ACGT letter was refused, the protocol text carried the manuscript numbers; the routes `__toolsGo('gear')` and `open_tool` gear open the GEAR mode; CAPS finder still works; no page errors.

## Notes
- KASP is a trademark of LGC; the tool only builds primers in KASP format (tail sequences as used with KASP master mixes). The KASP tool does not check homoeolog specificity.
- See also the licence notes given to the owner on 24 Dec 2026 (KEGG data in `gokegg_lite.json`, repository licence).

## Tools and versions
Python 3.13.18; Playwright for Python 1.63.0 with Chromium 158.0.8127.88; git 2.43.0.
