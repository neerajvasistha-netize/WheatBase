# Prompt for Gemini: recover the trait definitions

Paste everything between the two rules into Gemini, with `wheatbase_trait_worklist.csv`
attached and the Drive folder of wheat papers available to it.

---

You are extracting trait definitions from wheat genetics papers for a curated database. I will
check every row you return against the paper, so an invented definition is worse than no answer.

## Your input

The attached `wheatbase_trait_worklist.csv` lists 1,138 papers, highest priority first. Columns:

- `priority`, `records_unresolved` — how many database records depend on this paper. Work in this order.
- `problem` — which of two jobs this paper needs:
  - **`code undefined`** — the paper's trait abbreviations are known but not their meanings.
    Define each abbreviation in `abbreviations_to_define`.
  - **`no trait recorded`** — nothing is known about which traits the paper measured.
    List every trait it analysed (the traits in its GWAS/QTL tables).
  A paper may need both.
- `abbreviations_to_define` — the exact abbreviations to define, semicolon-separated.
- `doi`, `citation` — how to identify the paper.
- `source_key` — copy it into your output unchanged. It is the database's own key.

## What to do for each paper

1. Find the paper by DOI in the Drive folder. If it is not there, search the DOI on the web and use
   the publisher's or PubMed Central's full text.
2. Find where it defines its traits: usually a "Phenotyping" or "Materials and methods" subsection,
   an abbreviations list, the first mention in the Introduction, or a table or figure legend.
3. For each abbreviation, give the paper's own definition, with a verbatim quote of at most 25 words
   showing it, and where that quote is.
4. Give the unit of measurement if the paper states one.
5. If the paper uses the abbreviation but never defines it, say so — do not supply the usual meaning
   from the wider literature. The same letters mean different traits in different studies (SCN is
   "spikelet compactness" in one wheat paper and "cereal cyst nematode" in another), so a definition
   taken from general knowledge or from another paper corrupts the database.

## Output

Return **only** a tab-separated table, no prose before or after it, no commentary, no summary of what
you are about to do, no advice about how I should verify it. Begin with this header row exactly:

```
source_key	doi	abbreviation	full_trait_name	unit	where_defined	verbatim_quote	confidence
```

Then one row per abbreviation (or per trait, for a `no trait recorded` paper). Rules for the fields:

- `abbreviation` — exactly as in the worklist. For a `no trait recorded` paper, put `NOT_ABBREVIATED`
  and give the trait in `full_trait_name`.
- `full_trait_name` — the trait in the paper's own words, expanded. No abbreviations.
- `unit` — as the paper gives it (`cm`, `g`, `days`, `%`, `score 1-9`), or `NOT_STATED`.
- `where_defined` — e.g. `Methods, "Phenotypic evaluation"`, `Table 2 legend`, `Abbreviations list`.
- `verbatim_quote` — at most 25 words copied exactly from the paper, showing the definition.
  Replace any tab or newline inside it with a single space.
- `confidence` — `high` when the paper defines it explicitly; `medium` when you inferred it from
  context within the same paper (say how, in `where_defined`).

Four cases need a fixed answer instead of a definition. Use these exact tokens in
`full_trait_name`, fill `source_key`, `doi` and `abbreviation`, and leave the other fields empty:

- `NOT_IN_DRIVE` — you could not obtain the paper. Do not guess from the title.
- `NOT_DEFINED_IN_PAPER` — the paper uses the abbreviation but never defines it.
- `NOT_IN_PAPER` — the abbreviation does not appear in the paper at all.
- `PAYWALLED` — you reached only the abstract.

A paper you cannot get still gets its rows, with `NOT_IN_DRIVE`. Never skip a worklist row silently,
and never stop to ask whether to continue.

## Worked example

These two papers are already done, by exactly the method above. Match this standard.

`10.1186/s12870-022-03874-5` defines nine GlutoPeak parameters in its Introduction, so `PMT` becomes:

```
EX_10_1186_S12870_022_03874_5	10.1186/s12870-022-03874-5	PMT	Peak maximum time	s	Introduction, GlutoPeak parameter list	peak maximum time	high
```

`10.1007/s00122-025-04929-5` measures stem elasticity, stem strength and three lodging indices, so
`LI1` becomes a `medium` row: the title and Table S3 name it as one of three lodging indices, but the
formula behind index 1 specifically has to be read off the Methods.

## Pace

Do 25 papers per reply, in worklist order. End each reply with the table's last row and nothing
else. I will reply `next` for the following 25. Do not re-send rows you have already returned.

---

## Notes for the curator (not part of the prompt)

- The prompt is deliberately strict about format because the returned rows are loaded into
  `web/seed_*.json` by script. If Gemini returns prose around the table, the load will still work —
  the loader reads only lines with 8 tab-separated fields — but rows with the wrong column order
  will be rejected.
- `confidence: medium` rows should be spot-checked against the paper before loading; `high` rows
  carry their own quote, which the loader can verify is present in the PDF text where one is held.
- Expect `NOT_DEFINED_IN_PAPER` to be a common and correct answer. The atlas keeps those as the
  paper's own abbreviation shown verbatim, which is already the current behaviour.
- The two worked-example papers are in the worklist's history, not the worklist itself: they were
  resolved in December 2026 and are the model for what a good answer looks like.
