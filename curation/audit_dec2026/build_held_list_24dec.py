"""Builds audit_24dec_held.csv: records from the two audit workbooks that were NOT changed on 24 Dec 2026, with the reason.
Run from the repo root: python3 -I curation/audit_dec2026/build_held_list_24dec.py
Inputs: the first workbook parsed to JSON (list of Decision rows) and the id lists saved by the apply step."""
import csv, json, sys
first = json.load(open(sys.argv[1], encoding='utf-8'))          # parsed Decisions sheet of WheatBase_Flagged_Audit.xlsx
ids = json.load(open('curation/audit_dec2026/audit_24dec_second_workbook_ids.json', encoding='utf-8'))
applied = {r['id'] for r in csv.DictReader(open('curation/audit_dec2026/audit_24dec_applied.csv', encoding='utf-8'))}
rows, seen = [], set()
def add(i, wb, act, why, need):
    k = (i, wb, act)
    if k in seen: return
    seen.add(k); rows.append([i, wb, act, why, need])
HOLD = {'Hold name': 'No unique locus can be assigned from the single word and chromosome; the name is left unchanged.',
        'Hold position': 'The audit keeps the stored position unchanged until the paper row is checked.',
        'Check v2.0': 'Position may be on RefSeq v2.0; the assembly is not stated in the source text.',
        'Check rounding': 'Rounded or truncated coordinates; the paper value is needed.',
        'Check units': 'Probable unit slip (kb or Mb written for bp); the paper value is needed.',
        'Hold interval': 'Descending coordinates also occur in the extraction; the audit asks to preserve the paired values.'}
NEED = {'Hold name': 'Paper table row (name, marker, position).', 'Hold position': 'Paper table row and assembly.',
        'Check v2.0': 'Methods section: assembly of the physical map.', 'Check rounding': 'Paper table value.',
        'Check units': 'Paper table value and unit.', 'Hold interval': 'Paper table row.'}
for r in first:
    a = r.get('Action'); i = r.get('Record ID')
    if a in HOLD and i and i not in applied:
        add(i, 'first', a, HOLD[a], NEED[a])
for i in ids['fit_only_relabel_ids']:
    add(i, 'second', 'Relabel RefSeq v1.0 to v2.1 (not applied)',
        'The position fits the v2.1 chromosome length, but fitting is not proof of the assembly; the source paper does not say.',
        'Methods of the source paper.')
for i in ids['needs_manual_check_ids']:
    add(i, 'second', 'Needs manual check', 'The second audit could not decide the assembly or value.', 'Paper table row.')
for i in ids['unit_slip_ids']:
    add(i, 'second', 'Probable divide-by-1000 slip (not applied)', 'Stored bp value is 1000 times too small if the paper gives bp; unconfirmed.', 'Paper value and unit.')
add('SX-X015', 'both', 'Swap start/end and PVE (not applied)', 'First audit: preserve paired descending values; second audit: swap. The two conflict.', 'Paper table row.')
add('SX-04992', 'second', "Rename to 'QHd.dms-5A.1 (Reg-69)' (not applied)", 'The proposed name cannot be verified (supplement table S8C); the avg PVE 7.32 matches nothing stored. Only the assembly (RefSeq v2.0) was applied.', 'Supplement table S8C.')
add('V1345', 'second', 'Correction (no edit)', 'Record is already deleted from the atlas by seed_live.json.', 'None.')
with open('curation/audit_dec2026/audit_24dec_held.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['id', 'workbook', 'item', 'why_not_changed', 'needed_to_decide']); w.writerows(rows)
import collections
print(len(rows), collections.Counter(r[2] for r in rows))
