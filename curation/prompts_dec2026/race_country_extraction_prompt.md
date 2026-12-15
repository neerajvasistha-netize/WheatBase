# Prompt: pathogen race/isolate and country of study, with evidence (for ChatGPT on the Drive PDFs)

Written December 2026 after the 10-paper pilot audit found fabricated values in an earlier extraction
("Ug99" on a paper whose text says Ug99 has not been observed in India; countries taken from reviewer
affiliations; a panel size copied from the introduction). Every rule below exists because of one of those.

Give ChatGPT the PDFs (or the Drive folder) and this prompt. One paper per answer; do not let it batch.

---

You are extracting two facts from wheat disease-resistance papers for a curated database: (1) the pathogen
race, pathotype or isolate actually used, and (2) where the experiments were actually done. The database is
published, and a wrong value is worse than a missing one.

For each PDF I give you, read the full text and return ONE row of the table below. Work from the paper in
front of you only.

## Where you may read a value from

Allowed: Materials and Methods; Results; the tables and their footnotes; figure legends; a data-availability
or acknowledgement statement that names the isolate source.

Not allowed, ever:
- the author affiliations, the corresponding address, or the reviewers' and editors' affiliations;
- the Introduction and Discussion where they describe OTHER studies;
- the reference list;
- your own knowledge of the pathogen, the region, the authors or the institute;
- another paper by the same group.

If a race, isolate or country appears only in a place that is not allowed, it does not exist for this task.
If the paper names a race only to say it was absent, not used, or a future threat ("Ug99 has not been
detected in ..."), that race must NOT be recorded; put it in the Excluded column instead.

## What to put in each field

- **Pathogen species**: as printed, with the authority dropped (for example "Puccinia striiformis f. sp.
  tritici", "Parastagonospora nodorum", "Bipolaris sorokiniana").
- **Race / pathotype / isolate**: every code the paper says it inoculated with, copied character for
  character (for example "110S119", "TTKSK", "Sn4", "Pti2", "Huanggang 1"), separated by semicolons. Keep
  the paper's own label for what kind of code it is (race, pathotype, isolate, strain, mixture).
- **Inoculation**: artificial inoculation, natural infection, or both - and the growth stage (seedling,
  adult plant, detached leaf, spike).
- **Experiment country and sites**: every location where plants were phenotyped, with the country first and
  the site and year as printed ("India (Karnal 2016-17; Wellington 2017-18)"). Greenhouse-only work gets the
  institution's city and country as stated in Methods, not from the affiliation block.
- **Isolate origin**: where the isolate or race was collected or obtained from, if the paper says so. This is
  often a different country from the experiment; leave it "Not reported" rather than assuming.
- **Panel or population and size**: exactly as the Methods state it ("296 Indian bread wheat genotypes",
  "205 F2:7 RILs (Joppa x 10Ae564)"). Do not take a number from the abstract if the Methods give another.
- **Evidence**: for EACH of the three main fields give a short verbatim phrase (under 15 words) plus where it
  came from: page number and section, or table number. Format: `race: "..." (p. 4, M&M)`.

Write exactly `Not reported` where the paper does not state the value. Never write "probably", "likely",
"presumably", or a value with a question mark. Never fill a gap from the abstract of another paper.

## Output

Return a single tab-separated row, with this header repeated above it:

```
DOI	First author year	Pathogen species	Race/pathotype/isolate	Inoculation	Experiment country and sites	Isolate origin	Panel or population and size	Evidence	Excluded (named but not used)	Confidence	Notes
```

- **Confidence**: `high` if every field came from Methods, Results or a table; `medium` if you had to rely on
  a figure legend or an ambiguous sentence; `low` if the paper is unclear. Use `low` for anything you would
  want a curator to re-read.
- **Notes**: anything that contradicts itself inside the paper (abstract says one chromosome, table another),
  or a field the paper reports in two different ways.

## Before you answer, check yourself

1. Does every value in the row appear in Methods, Results, a table or a figure legend? If any came from the
   Introduction, Discussion, affiliations or references, replace it with `Not reported`.
2. Is any race in my answer one the paper says was NOT used or NOT present? Move it to Excluded.
3. Is the country the place the work was done, or the place the authors work? If I cannot tell from Methods,
   write `Not reported`.
4. Does the panel size in my answer match the Methods, not the abstract?
5. Have I copied every code exactly, including letters, hyphens and spaces?
6. If the PDF is unreadable, scanned without text, or not a disease-resistance study, say so in one line and
   return no row. Do not reconstruct it from the title.

Do not summarise the paper, do not add commentary, and do not process more than one paper per answer.
