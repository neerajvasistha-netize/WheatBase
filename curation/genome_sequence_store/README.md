# Stored Chinese Spring sequence for the primer tool (8 Dec 2026)

The Claude page cannot contact outside servers, so the primer tool there cannot fetch sequence from NCBI.
`web/seq/` holds 6 kb of IWGSC RefSeq v1.0 sequence starting at the position the primer tool loads for every positioned
record (16,215 merged windows, 84 Mb, 27 MB gzipped, stored as plain .txt because the Claude page serves no .gz; index.json = per chromosome [start, end, offset]), fetched from the
Ensembl REST API (`fetchens.py`, 50 regions per request) and packed by `packseq.py`. The window list came from the page itself
(record start, or peak - 0.5 Mb, converted from v2.1 to v1.0 by the page's anchor-gene conversion). 55 windows that Ensembl did
not return (mostly at chromosome ends) are missing. On the website the tool still loads 20 kb from NCBI and uses the stored copy
only if NCBI cannot be reached.
