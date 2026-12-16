# Build pipeline

This folder holds everything used to build `../index.html` (MCP Game Day) and the data behind the
"MCP characters: stats, powers and roles" page. A clean run from this folder reproduces the published
page byte for byte (checked 9 Dec 2026).

## Layout

| Path | What it is |
|---|---|
| `build.py` | Assembles Game Day from `combine/` and runs each `*_stage.py` in turn (analysis, roles, cards, gems, meters, Horsemen, leader). The stage files run inside `build.py`'s namespace, so they don't run on their own. |
| `combine/` | Page shells (`gameday.html`, `crisis.html`), deployment script and crisis map data. |
| `chars/` | Character model: `metrics.py` (dice maths), `effective.py`, `sim.py`, `build_data.py` (rows, roles, verdicts), `field_build.py` (merges the duel results), `rebuild_characters.py` (characters page). Their outputs (`characters.json`, `focus.json`, `roles.json` …) are included. |
| `chars/field/` | The duel simulator `fieldsim.py`, its inputs (`cards.txt`, `extras.json`, `conds_raw.txt`, `objdata.txt`, `objcarry.txt`, `oppchars.json`, `jarvistags.txt`, `supporttext.txt`, `jarvis_cards.txt`) and its stored results (`field*.json`). |

## Rebuilding

The scripts use absolute paths under `/home/claude`, so copy this folder there (or swap the prefix
with `sed`) before running.

1. Only if the model changed: rerun the duel. `python3 fieldsim.py <keys>` writes `field_part.json`
   and `python3 fieldsim.py burst <keys>` writes `field_burst_part.json`; merge them into `field.json`
   and `field_burst.json` (or the `_gems` files for loadout keys containing `+`). A full run of all
   334 keys takes about 4 minutes on two processes.
2. In `chars/`: `python3 metrics.py && python3 build_data.py && python3 field_build.py && python3 build_data.py && python3 rebuild_characters.py`
3. In the root: `python3 build.py`, which writes `combine/index.html`.

Publishing the page and uploading `characters.json` and `focus.json` to the characters page is done
from Claude's artifact tools, not from here.

## Sources

Stats, attack and power names, costs and the coded effects in the data files were read from Jarvis
Protocol on 7 Dec 2026. No card rules text is stored: effects are reduced to codes and counts, so check
the real card when in doubt. The rulebook is the authority where the two differ.

## Live page newer than `combine/` (14 Dec 2026)

The Rosters tab and the 14 Dec review fixes were made on the live Game Day page, not in `combine/`, so `build.py` no longer
reproduces the published page. For a model-data change, build twice (before and after the change) and carry the difference
into the live page with `python3 patch_gd.py A.html B.html live.html out.html`: unchanged JSON constants are swapped whole,
changed ones are patched card by card, so the live page's own edits stay. First used for the A-Force card check (change 33).

## Hand-written summaries (16 Dec 2026)

Matthew asked for hand-written strengths, weaknesses, In short and Power notes for every character, one affiliation at a time.
They live in `chars/build_data.py` (`FOCUS`, `POWER`, group lists) and come out in `chars/focus.json`, which Game Day's
Characters tab reads. The characters page takes `chars/focus_page.json` instead (only the Inhumans, Wakanda and splash rows,
since that page is built around his rosters). Done: Inhumans, Wakanda, splashes (7 Dec), Uncanny X-Men (16 Dec, 24 cards).
For Game Day, carry the change into the live page by setting `hand`, `st`, `wk`, `pr` and `vd` on those slugs in `CH_CARDS`
(`patch_gd.py` can't patch a list into a string), and update the count in the Characters tab's note.
