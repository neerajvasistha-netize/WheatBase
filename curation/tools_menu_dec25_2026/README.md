# Tools menu headings (25 Dec 2026, 18:11)

Owner: "in tool section both genetic and genomic tool writup are not active". The "Genetic tools" and "Genomic tools" headings in the Tools
drop-down were plain text. `apply_tools_menu_headings.py` makes each a button with an arrow that opens that group's Tools page (`#genetic`
opens on Meta-QTL, `#genomic` on Sequence toolkit, each with the group's intro text and tool pills). Tested headless: both headings, a repeat click
on the same group, a normal menu item, and keyboard focus; no page errors. The in-page pill bar keeps its group label as text.
