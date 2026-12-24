# PCR primer design drop-down (24 Dec 2026)

The Genomic tools menu entry and the tab are named **PCR primer design** (short form, at the owner's request; the long form "Polymerase chain reaction (PCR) primer design" was used for a few hours on 24 Dec 2026). The pane opens with a "Primer design type" drop-down with five options:

| Option (drop-down label) | What it is | Code |
|---|---|---|
| Standard | primer pairs in a pasted or loaded sequence (unchanged) | `designPCR`, `runPCR` |
| Kompetitive Allele-Specific PCR (KASP) compatible | allele-specific primers with the standard FAM and HEX tails plus a common reverse primer | `designKASP`, `runKASP` (restored unchanged from the version before commit bc0241e) |
| Allele-Specific PCR (AS-PCR) compatible | AS-PCR / Amplification Refractory Mutation System (ARMS) from `up[A/G]down`, optional second mismatch (Liu et al. 2012, Plant Methods 8:34) | `designASP`, `runASP` (see `../asp_tool_dec24_2026/`) |
| Gel-based Endpoint Allele Recognition (GEAR) | two allele-specific forward primers plus one common reverse primer, with a 40-nt non-plant tail on one allele-specific primer so the alleles differ by 40 bp on a 4% agarose gel | `designGEAR`, `gearRun("gr",false)` (primers from `designKASP`) |
| Dual Gel-based Endpoint Allele Recognition (Dual-GEAR) | the GEAR primers with the FAM tail (first allele) and HEX tail (second allele) directly 5' of the gene-specific part, and the 40-nt tail 5' of the dye tail on one primer; one primer set for a gel read-out or a fluorescence read-out | `designGEAR`, `gearRun("dg",true)` |

Renamed on 24 Dec 2026 from "Standard primer design", "KASP primer design" and "Allele-specific primer design"; GEAR added the same day, then all names in this tool spelled out (the CAPS enzyme finder was left unchanged) and Dual-GEAR added as the fifth option.
Option values are `std`, `kasp`, `asp`, `gear`, `dgear`; element ids of the first four sections are unchanged.

The CAPS enzyme finder stays its own tool.

## How it is wired
- `tp-pcr` holds the drop-down (`#ppMode`) and five sections: `#ppStd`, `#ppAsp`, `#ppKasp`, `#ppGear`, `#ppDual` (ids `dgSeq`, `dgTm`, `dgAl`, `dgTail`, `dgTailDef`, `dgGo`, `dgEx`, `dgOut`, `dgTailNote`).
- `ppMode(m)` shows one section. `tTab('asp')`, `tTab('kasp')`, `tTab('gear')` and `tTab('dgear')` open the PCR pane in that mode, so the record buttons
  (Allele-Specific PCR (AS-PCR) compatible, Kompetitive Allele-Specific PCR (KASP) compatible, GEAR and Dual-GEAR primers for the SNP), `__toolsGo`, the assistant's `open_tool`
  (`allele_specific_primer`, `kasp`, `gear`, `dual_gear`) and the search rows land on the right option. The `dual_gear` search row (`/dual[\s-]*gear/`) sits before the `gear` row so that "dual gear" does not match plain GEAR.
  `__toolsGo('pcr', ...)` (primers in a region) switches to Standard.
- Leaving the pane and coming back keeps the chosen mode.

## Spelled-out names
The tool's own name stays short (PCR primer design). Every other abbreviation in the PCR tool is spelled out where it first appears in each section: polymerase chain reaction (PCR), Kompetitive Allele-Specific PCR (KASP), Allele-Specific PCR (AS-PCR), Amplification Refractory Mutation System (ARMS),
Gel-based Endpoint Allele Recognition (GEAR), Dual-GEAR, single nucleotide polymorphism (SNP), melting temperature (Tm), nucleotides (nt), base pairs (bp), FAM (carboxyfluorescein), HEX (hexachlorofluorescein),
Tris-borate-EDTA (TBE), Basic Local Alignment Search Tool (BLAST), F2 (second filial generation). `dropdown_test.py` checks each section's text for abbreviations used without their phrase (all empty).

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
- **The manuscript's own 40-nt tail sequence.** The Methods point to "Table 1" for it, but in the file supplied Table 1 is the RNA-seq read table and the primer table is absent. The page therefore starts with the designed default tail below; replace it with the laboratory's tail once the sequence is known (set `GEAR_TAIL_DEFAULT` in `index.html` and the note text).
- Primer mix concentrations, the annealing time of the touchdown cycles, and the allowed product-size range (the 50-130 bp range is this tool's own).
- The bioRxiv preprint of the same work (10.1101/2025.04.12.648525) describes a 20-nt tail and a 3% gel with KASP mix; the revised manuscript (40 nt, 4%) was followed. The publisher page could not be fetched from here, so the published table was not seen.
- Primers come from this page's own code, not PolyMarker; homoeolog specificity is not checked (stated on the page).

## Default 40-nt non-plant tail (`GEAR_TAIL_DEFAULT`)
`GCTACTCACCTGCAAACACGGTCATAGATTAGCCTCCTTC` (40 nt, 14 C, 10 A, 10 T, 6 G, GC 50.0%). **This is a synthetic sequence designed for WheatBase, not the tail of the manuscript, and it has not been tested on a gel.**
Both the GEAR and the Dual-GEAR Tail boxes are filled with it at start-up, and the "Use the default tail" buttons restore it.

Method (all code in `design_gear_tail.py` and `check_tail_dual_and_blast.py`, results in the JSON files):
1. 6,000 random 40-mers (seed 20261224) passing: GC 45-55%, no run of 4 identical bases, no dinucleotide repeated 3 times, longest self-complementary stretch <= 7 nt. Ranked by the worse of hairpin and homodimer free energy at 55 C (Primer3: 50 mM monovalent, 1.5 mM divalent, 0.2 mM dNTP, 250 nM DNA; these conditions are my assumption for a standard 1x Taq buffer). 2,164 of the 6,000 had no hairpin or homodimer structure.
2. The best 60 were re-scored on 400 random primers (18-26 nt, GC 40-60%), each with a random common reverse primer, counting hairpin (< -2 kcal/mol), self dimer, 3'-end self dimer, 3'-end dimer with the reverse primer and primer-reverse dimer (each < -6 kcal/mol) when the tail is added 5' of the primer. Primer3 accepts at most 60 nt, so tailed primers were judged on their last 60 nt. Untailed baseline: 18 problems over 400 primers.
3. Dual-GEAR check: the 12 best tails were placed in front of the FAM tail and of the HEX tail (200 random primers, also against the untailed partner primer). The plain-GEAR rank 1 tail (CTTGTACCATATAGTGGGCACATGCACGACGATTGGATAG, 15 problems) had 26 Dual-GEAR problems; the rank 5 tail had 13 (baseline dye-tailed primers without the 40-nt tail: 25). Rank 5 was chosen; its plain-GEAR count is 18, equal to the untailed baseline.
4. Chosen tail: Tm 74.3 C (Primer3), longest run 3, longest self-complementary stretch 4 nt, no hairpin (dG 0.0), homodimer dG +5.8 kcal/mol (not favourable), longest shared stretch with the FAM tail 6 nt and with the HEX tail 5 nt; tail + HEX last-60-nt homodimer dG -4.7 kcal/mol (above the -6 problem limit).
5. BLAST (NCBI URL API, BLASTN 2.18.0+, core_nt with 133,840,724 sequences, 24 Dec 2026): word size 7, expect 1000, low-complexity filter off, reward 1, penalty -3, gap costs 5/2, limited by Entrez query to Triticum aestivum and to Viridiplantae. Longest alignment 22 nt (90.9% identity) in wheat and 23 nt (91.3%) in green plants; none of 25 nt or more; smallest E value 11 (wheat) and 3.3 (green plants), so no significant hit. The hit list was capped at 500 sequences (ranked by E value), so shorter, weaker alignments beyond it were not listed.
These are computer checks only: Primer3's thermodynamic model and a similarity search do not show how the tail behaves in a real multiplex gel reaction.

## Dual-GEAR (the fifth option)
Requested by the owner (24 Dec 2026): "Dual-GEAR: it will also FAM and HEX ... along with 40 nt tail". **Not described in the manuscript and not tested.** The interpretation taken:
- first allele primer: [40-nt tail if this allele is the tailed one] + FAM tail (`GAAGGTGACCAAGTTCATGCT`) + gene-specific part; second allele primer: [tail if tailed] + HEX tail (`GAAGGTCGGAGTCAACGGATT`) + gene-specific part; common reverse primer unchanged.
- Gel read-out: untailed product S + 21 bp, tailed product S + 21 + 40 bp, heterozygote both (S = product without tails). Fluorescence read-out: first allele FAM, second allele HEX, heterozygote both, with a KASP-type master mix (its protocol is not given; the page says to follow the maker's).
- The tailed primer is long (85 and 89 nt for the example on its two strands); the page notes that oligos over about 60 nt are usually ordered with polyacrylamide gel electrophoresis (PAGE) or high-performance liquid chromatography (HPLC) purification, and that the FAM and HEX tail sequences belong to the KASP system of LGC.
- The gel read-out reuses the manuscript's GEAR protocol; the page states that the manuscript has no fluorescence read-out.

## Test
`dropdown_test.py` (headless; serve `web/` on port 8767 first). Result on this change: five options with the spelled-out labels; exactly one section visible per mode; no duplicate element ids; Standard gives 8 pairs; allele-specific gives 2 strand tables;
KASP gives 2 strand panels with both tails; 48 KASP designs on random flanks (6 SNP types) all passed an independent check (3' base = allele, primer matches the flank, product 50-130 bp, common reverse = reverse complement of the product end);
GEAR: 72 designs on random flanks passed the same check, the tail went to the chosen allele, band sizes S, S+40 and both, a 30-nt tail gave S+30, a tail with a non-ACGT letter was refused, the protocol text carried the manuscript numbers, the Tail boxes are filled with the default at start-up and the buttons restore it, plain GEAR output carries no dye tail or fluorescence column;
Dual-GEAR: order tail, dye tail, gene-specific part verified on the example and on 16 random designs (tail on either allele), band sizes S+21 and S+61 and both, fluorescence column FAM, HEX and both, an empty tail gives the placeholder, a 30-nt tail gives S+51, a bad tail is refused;
routes `__toolsGo` (asp, kasp, gear, dgear) and `open_tool` (kasp, gear, dual_gear, allele_specific_primer, primer_design) open the right mode; search rules: "dual gear" matches the Dual-GEAR row and not "gearbox"; no abbreviation is used without its spelled-out phrase in any of the five sections; CAPS finder still works; no page errors.

## Notes
- KASP is a trademark of LGC; the tool only builds primers in KASP format (tail sequences as used with KASP master mixes). The KASP tool does not check homoeolog specificity.
- See also the licence notes given to the owner on 24 Dec 2026 (KEGG data in `gokegg_lite.json`, repository licence).

## Tools and versions
Python 3.13.18 and primer3-py 2.4.0 (tail design, cloud copy of Claude Science; the copy on the owner's computer could not install Primer3); NCBI BLAST through the URL API, program BLASTN 2.18.0+ (reported by the service); Playwright for Python 1.63.0 with Chromium 158.0.8127.88 (page test); git 2.43.0.
