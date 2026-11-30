# BRIEF — code review and full smoke run after group_111 (ChatGPT agent, 2026-11-30)

**Build under test:** https://yvashchuk.github.io/DotBC/ — the short link redirects to the published game and keeps `#N` anchors. Stay on that site and its `#N` anchors only. It is the build of `main` at `434aca8` (registry v2.213).

**Archive:** the attached ZIP is the repository at the commit that carries this brief (the root folder name carries the hash; `dist/audio/` — 600 MB of narration — was stripped before packing). It is a read-only reference: read and run it, never modify it, never use it to alter the running game.

**Since your last run (2026-11-19).** All nine findings of your two reports were confirmed and fixed in **group_111**: the copper ring keeps the condition of the ways it opens (§182 → 1004 needs the diving suit) and gives no trophies of a skipped fight (§1177 → the three doors, §588 → the building); «Готово» in the pick-up dialog survives F5; a riddle answer typed in quotes counts; on a phone the pick-up dialog's buttons and the map's Close are 44 px targets; checklist rows C61, C64, A11 rewritten, B5, C66, C70 extended. The maintainer's automated runs pass on this build: battery ALL GREEN, smoke 33/33, gate probes 28 + 1 external, branch probes 7/7, fidelity probes 145/145.

This run has three parts: **A** — the automated tests in your sandbox, **B** — all 92 checklist rows live in the browser, **C** — a review of the code no outside reviewer has read yet. Zero findings is a valid result: report only what you can show.

## 1. Read first

- `MANUAL_SMOKE_CHECKS.md` — the checklist and the source of truth: **92 rows** (A1–A17 combat, B1–B5 interface, C1–C70 verification). Columns (Russian): «Вход» = where to start, «Подготовка» = preparation, «Шаги» = what to do, «Ожидаемо» = what must happen.
- `audit_cycles/recheck_2026_09/SMOKE_BRIEF_chatgpt.md`, sections 1–3 — how to drive the game (interface glossary), verdicts and evidence. Its tables are an older English rendering of rows A, B and C1–C19: where they differ, the Russian row wins.
- `assets/GAME_RULES.md` — the rules as the engine implements them.
- `audit_cycles/recheck_2026_11/REGISTRY_DIGEST.md` — every intentional change, groups 107–111 at the top.
- `tests/README.md` and `tests/smoke/README.md` — how the tests run.

## 2. Pre-flight (opens your report)

1. The exact URL after the redirect, the browser, the window size, date and time; what your sandbox has (Node version, Python 3, a Chromium or not).
2. Build signatures — both must hold:
   (a) clean start (section 4), type `#1214`; in the pick-up dialog press «Готово» without taking the diving suit; press F5 — the dialog does **not** come back and the bag has no suit;
   (b) ☰ Меню → Français, type `#1113`, answer «la toile» **with the guillemets** — §1131 opens. Switch back to Russian.
   If a signature fails, stop and report: the site serves an older build.
3. What you can do in the browser: reload keeping storage (F5); make the window narrower than 480 px; the keyboard (Tab / Enter / Esc / M); switch the interface language (☰ Меню); upload a file. A row that needs what you cannot do is BLOCKED (say why); sound is N/A.

## 3. Part A — the automated tests (in your sandbox, from the archive)

- **A1. The battery.** From the repository root: `node tests/run_all.js` (Node 18+ and Python 3; `acorn` is vendored, no `npm install` needed). Expected last line: `BATTERY: ALL GREEN (17 harnesses + 6 dist checks + baseline)`. Report the summary and every non-PASS line verbatim.
- **A2. The browser scripts** — only if your sandbox can start a Chromium: serve the archive root with `python3 -m http.server 8001`, then run `node tests/smoke/smoke_run.js`, `gate_probes.js`, `branch_probes.js`, `fidelity_probes.js` (each takes the game URL as its first argument; default `http://localhost:8001/dist/dungeons-of-the-black-castle.html`). They need `playwright-core` and launch `channel: 'chrome'`: you may copy them outside the archive and change only the launch line to your Chromium — say exactly what you changed. Expected: smoke 33/33, gate 28 + 1 EXTERNAL, branch 7/7, fidelity 145/145. If no browser starts, mark A2 BLOCKED (ENV); do not substitute a DOM model.

## 4. Part B — the checklist live in the browser

### Heroes
- **Clean start (the tester hero).** ☰ Меню → «🗑 Новая игра» → «Да» erases the save and returns to the title; then type `#N` in the address bar: the page reloads onto paragraph N with the tester hero «Тестер» (МАСТЕРСТВО 12, ВЫНОСЛИВОСТЬ 24, УДАЧА 12; Огонь 2, Исцеление 2, Сила 2, Слабость 2, Копия 1, Плавание 1). The checklist assumes this hero unless «Подготовка» says otherwise.
- **Created hero.** When «Подготовка» names spells or their absence, create the hero from the title with those spells (10 points; the rest into Исцеление / Сила / Слабость).
  - Block 2: **Огонь 2, Копия 2, Исцеление 2, Сила 2, Слабость 2** — no Левитация and no Плавание (C58, C60, C63).
  - Block 3: **Левитация 2, Исцеление 2, Огонь 2, Сила 2, Слабость 2** — no Копия (C47); for the `#944` part of C53 a separate hero with exactly one Плавание charge.
- A `#N` typed in the address bar keeps the hero and the bag. A row that says «новая игра» starts clean. Items are offered in the pick-up dialog — take them with «+ Взять».

### Blocks (in this order)

| Block | Rows | Theme |
|---|---|---|
| 1 | C61, C64, C66, C70, A11, B5 + N1–N3 | the group_111 repairs (section 5) |
| 2 | C58–C60, C62, C63, C65, C67–C69 | the other Carbon repairs (groups 107–109) |
| 3 | C32–C57 | the November rows |
| 4 | C1–C31 | the verification cycle and the interface (C14 — the four languages; C16, C17 — the phone parts need a narrow window; C27, C28 — sound, N/A) |
| 5 | A1–A10, A12–A17 | combat mechanics |
| 6 | B1–B4 | the interface |

## 5. The maintainer's tasks (block 1)

- **N1 — the ring past the guardhouse.** With the ring «Кольцо» (`#88`) at `#588` press «💍 Надеть медное кольцо и пройти мимо»: only «💍 Пройти мимо (845)»; no way into the guardhouse (§159) and no whistle, bracelet or gold.
- **N2 — the trophies still follow a victory.** Without the ring, win the fight at `#1177` by the sword: «… (358)» is offered and §358 offers the card deck in the pick-up dialog.
- **N3 — answers in quotes, all languages.** At `#1113`, typed together with the quote marks: English “the web” → §1131; French « la toile » (spaces inside the guillemets) → §1131; French «la table» → the attempt is spent (a wrong word stays wrong in quotes); Ukrainian «павутина» (as the Ukrainian §28 teaches) → §1131.

## 6. Part C — the code review

The three Gemini 4 Carbon tracks reviewed the code at `7fdf978`. What changed after it has been read by no outside reviewer:
- `audit_cycles/recheck_2026_11/CODE_CHANGES_7fdf978..434aca8.diff` — `src/game_logic.js`, `src/game_shell_top.html`, `src/map_module.js`, `src/mobile.css` (54 hunks, groups 107–111);
- `audit_cycles/recheck_2026_11/DATA_CHANGES_7fdf978..434aca8.md` — 113 paragraphs of `src/game_structure.js` and the new items of `src/registries/items.json`, key by key;
- the registry digest explains why each change was made; read the full files around a hunk when you need context.

Look for:
- a choice or a button that the engine draws without the choice's own condition (the class of the §182 ring defect);
- state changed after the save, or not restored after F5, a revisit or a language switch (the class of «Готово»);
- a grant, a charge or a cost applied twice or not at all; trophies without a victory;
- data that contradicts the Russian text of its paragraph (`src/locale.ru.js`);
- a UI string missing in one of the four locales; an exception path; dead code;
- in the tests: a check that calls a game function where a player would click or tap, or that would still pass if the feature broke.

Each finding: the file and line (or the paragraph and key), a quote, why it is wrong, and — where you can — how to see it in the live game.

## 7. Rules

- In the browser: only clicks, typed answers and the keyboard — no DevTools, no console, no storage editing, no URL other than the game and its `#N`.
- Report only what you saw or can prove; quote the screen or the code verbatim. Mark inferences as such.
- Not defects (documented behaviour): F5 during a fight restarts it with full enemy stamina (C19); a language cannot be switched inside an open combat, luck or pick-up dialog — enter each language separately (CHECK-01); §391 without Плавание, Левитация or the diving suit ends the adventure, as in the book; C19's Russian-layout «ь» may be BLOCKED in your browser (an environment limit).
- One screenshot per FAIL or UNCLEAR at the decisive moment, plus one per block.
- After each block or part, write its results into the report draft and print a one-line progress note.
- If the browser dies or the session runs out, do not retry: deliver the partial report and list what was not run. A continuation run (first message «Continue: …») creates its heroes again and does not repeat rows already PASS.

## 8. Deliverable

`REPORT_chatgpt_code_smoke_2026-11-30.md`:
1. the pre-flight;
2. Part A — the battery summary and the four script results (or BLOCKED with the reason);
3. Part B — one line per row and task: `id | verdict (PASS / FAIL / BLOCKED (reason) / UNCLEAR / N/A) | one-line observation`;
4. Part C — the code findings;
5. a findings table `id | part (A / B / C) | row or file:line | § | quote | expected | class (game / code / test / checklist / environment) | severity (P0–P3)`;
6. an anomalies JSON — `[{id, part, row, file, section, quote, expected, class, severity, fix}]`;
7. the screenshots in one ZIP.

Offer the files for download and print the report in the chat.
