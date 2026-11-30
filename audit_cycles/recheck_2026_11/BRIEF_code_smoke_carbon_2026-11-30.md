# BRIEF — Gemini 4 Carbon, Track 5: the code since 7fdf978 and the smoke checklist, read from the source (2026-11-30)

## Why this track

Your Tracks 1–3 (19 November) reviewed the bundle at `7fdf978`. Their findings and two live runs by ChatGPT were fixed in groups 107–111 (registry v2.209 → v2.213): the engine changed in 54 places and the data of 113 paragraphs changed. No outside reviewer has read that new code. In parallel, a ChatGPT agent plays all 92 rows of the smoke checklist in a browser. Your part is the view from the source: review the new code, and for every row of the checklist decide whether the code and the data **can** produce what the row expects — and review the automated tests that are supposed to guard those rows.

Zero findings is a valid result. Three real defects are worth more than thirty doubtful ones.

## 0. The bundle

One chat. Every text file is wrapped between `##### BEGIN FILE …` and `##### END FILE …`.

| File | What it is |
|---|---|
| `00_BRIEF.txt` | this brief |
| `01_game_logic.txt` | `src/game_logic.js` — the engine (state, choices, combat, saves, the pick-up dialog, item powers, riddles) |
| `02_map_module.txt` | `src/map_module.js` — the map |
| `03_game_shell_top.txt` | `src/game_shell_top.html` — the page, its CSS and the shell scripts |
| `04_mobile.css.txt` | `src/mobile.css` — the layout at ≤ 960 px (44 px targets) |
| `05_game_structure.txt` | `src/game_structure.js` — `GD`: the 1221 paragraphs' data (choices, conditions, fights, auto_items, ring_pass, pearl, …) |
| `06_items.json.txt` | `src/registries/items.json` — the items and flags |
| `07_locale_maps_all.txt` | the four locales without the paragraph texts: `ui`, `items`, `spells`, `enemies`, `map`, riddles |
| `08_ru_scenes.txt` | the Russian texts (the canon) of the 249 paragraphs the checklist names or the data changes touched, and the choice labels of all 1221 paragraphs |
| `09_MANUAL_SMOKE_CHECKS.txt` | the checklist: 92 rows (A1–A17, B1–B5, C1–C70); columns «Вход» = where to start, «Подготовка» = preparation, «Шаги» = steps, «Ожидаемо» = what must happen |
| `10_GAME_RULES.txt` | `assets/GAME_RULES.md` — the rules as the engine implements them |
| `11_CODE_CHANGES.txt` | `git diff 7fdf978..434aca8` of `game_logic.js`, `game_shell_top.html`, `map_module.js`, `mobile.css` |
| `12_DATA_CHANGES.txt` | the 113 changed paragraphs of `GD` and the new items, key by key |
| `13_REGISTRY_107-111.txt` | the registry digest of groups 107–111: why every change was made |
| `14_smoke_scripts.txt` | `tests/smoke/smoke_run.js` (33 checks), `gate_probes.js` (28 + 1), `branch_probes.js` (7) |
| `15_fidelity_probes.txt` | `tests/smoke/fidelity_probes.js` (145 probes) |
| `16_tests_README.txt` | `tests/README.md` and `tests/smoke/README.md` |
| `17_HANDOFF.txt` | `HANDOFF.md` — the project state, open items, lessons |

## 1. Pre-flight — mandatory, before any analysis

1. List the files you received with their exact `##### END FILE …` line (expected: 18 files, `00` → `17`).
2. Quote the first line of `function riddleArticleless` from `01_game_logic.txt`, the value of `GD["1177"].ring_pass` from `05_game_structure.txt`, and the first 60 characters of the «Ожидаемо» cell of row C61 from `09_MANUAL_SMOKE_CHECKS.txt`.
3. Say how many rows you count in `09_MANUAL_SMOKE_CHECKS.txt` (expected 92) and how many `await check(` calls `smoke_run.js` has in `14_smoke_scripts.txt` (expected 32; C18 records two results, so the report counts 33).

If a file has no END line, say so and stop.

## 2. What is settled — do not re-open

- The registry's closed decisions (`13_REGISTRY_107-111.txt`, `17_HANDOFF.txt`): re-open one only with new evidence, citing the item id.
- The author's decisions: the old man's secret door opens only in the castle wall at §70; the item powers (the copper ring, the black pearl and the Green Knights' eyes, the flying carpet and the diving suit, the children's secret); §625 the trophy sword; §600 the candle with the flint; §462 a real second flask.
- Documented behaviour, not defects: F5 during a fight restarts it with full enemy stamina; the language cannot be switched inside an open combat, luck or pick-up dialog; §391 without Плавание, Левитация or the diving suit ends the adventure, as in the book.
- The Russian text is the canon; the translations are out of scope here.

## 3. The tasks

**T1 — the code review.** Read `11_CODE_CHANGES.txt` and `12_DATA_CHANGES.txt` with the whole engine in front of you. Look for:
- a choice or a button the engine draws without the choice's own condition (the class of the §182 ring defect fixed in group_111);
- state changed after the save, or not restored after F5, a revisit, a language switch or an import (the class of «Готово» fixed in group_111);
- a grant, a charge or a cost applied twice or not at all; trophies without a victory;
- data that contradicts the Russian text of its paragraph (`08_ru_scenes.txt`);
- a UI string missing in one of the four locales; an exception path; dead or unreachable code.

**T2 — the smoke checklist from the source.** For every one of the 92 rows: follow «Вход», «Подготовка» and «Шаги» through the code and the data, and decide whether the engine produces «Ожидаемо». Verdicts:
- **PASS** — the code and the data produce it: one line naming the path (function → key, e.g. `renderItemPowers → GD["182"].ring_pass, passesInventoryCheck`);
- **FAIL** — they cannot, or they produce something else: quote the code or the data and the words of «Ожидаемо» it contradicts;
- **UNCLEAR** — it depends on layout, timing, randomness or the browser: say exactly what a live tester must look at;
- **N/A** — sound or phone hardware.
A row whose wording no longer matches the game (the class of C61 / C64 / A11 fixed in group_111) is a **checklist** finding, not a game defect.

**T3 — the tests.** Map every checklist row to the automated checks that guard it (`smoke_run` ids such as `S-PICKUP-F5`, gate `G-NN`, branch probes, fidelity probe ids such as `*-G111`) or to «none». Then find: checks that call a game function where a player would click or tap (the lesson of `S-PICKUP-F5`, rewritten in group_111); checks that would still pass if the feature broke; rows that matter and have no automated guard. For each gap that matters, propose the smallest check (what to open, what to do, what to assert).

## 4. Rules of evidence

- Quote verbatim; cite the file and the function (or the paragraph and the key). Mark every inference as such.
- Work only from the uploaded files — no memory of other editions of the book, no web.
- Do not invent rows, paragraphs, items or functions.
- Never cut a finding, a table row or the JSON in half.

## 5. Answers — one per message, end each with `CONTINUE FROM …` or `TRACK COMPLETE`

1. Pre-flight + T1 (the code review findings).
2. T2 for the group_111 rows (C61, C64, C66, C70, A11, B5) and the other Carbon rows (C58–C60, C62, C63, C65, C67–C69) — one table `row | verdict | path or evidence`.
3. T2 for C32–C57.
4. T2 for C1–C31.
5. T2 for A1–A10, A12–A17 and B1–B4; then T3.
6. `CODE_SMOKE_FINDINGS.json` — one object per finding: `id` (`C5-NNN`), `part` (`T1` / `T2` / `T3`), `row`, `file`, `line_or_key`, `section`, `quote`, `expected`, `class` (`code` / `data` / `test` / `checklist`), `severity` (`P0`–`P3`), `fix` — and `CODE_SMOKE_REPORT.md` (the verdict counts per block, the findings by severity, the row → test map of T3, open questions), then `TRACK COMPLETE`.
