# WheatBase consortium contributions (Dec 2026)

The consortium is named **International Wheat Trait Discovery Consortium** (named 27 Dec 2026; before that the page called it "the WheatBase group"). The name appears on the page in the
Contribute dialog (tab "Join the consortium"), About (Consortium, Contribute to WheatBase, Consortium members), the footer and the Home news.
The database collection and the submission type keep their old internal names (`members`, `join`).

Members add or edit records through **Contribute** on the atlas. Every addition and every edit needs proof (DOI, the table or
figure, and an uploaded file). The curator approves; nothing changes before that. Members cannot delete records.

## What happens, end to end
1. **Member submits** (Claude page): the form writes one document `submissions/<member id>` (rules: members write only their own
   document; only the owner and editors read all). The proof files are uploaded with the `assets` capability
   (`upload: "interact"`) and stored as `{id, name, size, type}`; they open at `/_blob/<id>` for the curator only.
   On the public website there is no database: the form builds an e-mail to the curator (from the member's institutional address)
   and lists the proof files to attach.
2. **Curator reviews** (Claude page, "Review submissions"): sees the before/after table, the proof links, the DOI, possible duplicates and
   traits not in the atlas list. **Approve** applies the change to the live database at once (`reports/<id>`: the changed fields,
   a `ce` entry with who, when, DOI, table; new records get `contributor` and `contributor_id`) and writes a small
   `approved/<submission>_<record>` document (kind `new` | `edit` | `flag`, `applied:false`, no e-mail address).
3. **Website update** (scheduled task, about daily): reads `approved` documents with `applied == false`, runs
   `apply_approved.py`, which converts the positions (RefSeq v1.0, v2.1, 13 cultivars) and writes `web/fast/community.json`.
   `index.html` reads that file at start-up and lays it over the records, so the fast bundles are **not** rebuilt.
   Then: commit, push, republish `fast/community.json` to the artifact, write the converted positions back
   (`last_run/asm_writeback.json`) to the database `reports/<id>` documents and set `applied:true` on the `approved` documents.
4. **Contribution counts** are computed on the page from the records themselves (`contributor`, `ce`), so the website and
   the Claude page show the same table (About, "Contributions to the atlas"). The curator's review window has a summary with
   adjustable weights (default 1 per record added, 0.5 per record edited) and a CSV download. They are a guide for the order of authors.

## Running the sync by hand
```
python3 -I curation/consortium/apply_approved.py approved.json [--web web] [--citations citations.json] [--dry]
```
`approved.json` is the dump of the `approved` collection. A member who gives only a DOI gets a placeholder citation `doi:10...`:
look it up in Crossref and pass `--citations` (`{doi: "Authors (year) Title. Journal vol: pages"}`).

## Files
- `apply_approved.py` the sync; `test_flow.js` the end-to-end test (mock database; Playwright; needs a static server on `web/`).
- `web/fast/community.json` the overlay (edits by record id, new records, new sources, paper entries). It is small and goes to both places.
