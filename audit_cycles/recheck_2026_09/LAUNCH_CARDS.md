# LAUNCH CARDS — как запускать recheck-цикл 2026-09 у провайдеров

> **Статус 2026-09-27:** карточки — история цикла. С 11.09.2026 в репозитории нет `assets/illustrations/` (история переписана); архив для внешних аудиторов готовится так: скачать ZIP по хэшу коммита, удалить `dist\audio\` (605 МБ озвучки), запаковать (~25 МБ). Хэши коммитов в карточках до 11.09.2026 относятся к старой истории. Действующий порядок — в `HANDOFF.md`.

Бриф один (`BRIEF.md`, EN), треки два (A — UI/a11y, B — механики) + опциональный Track C (только стандарты, web). Комплекты файлов уже разложены:

- `_handoff/audit_upload_2026_09/trackA/` — 10 файлов, ~0.4 MB
- `_handoff/audit_upload_2026_09/trackB/` — 10 файлов, ~1.4 MB (самый тяжёлый — `book_text.md` 904 KB)

В каждом комплекте лежит копия `BRIEF.md` — прикладывать вместе с остальными, bare-именами, без путей в тексте сообщения.

**Порядок:** сначала Track A (самая свежая работа — UI этапов A/B), потом Track B. Track C — в любой момент параллельно, он не зависит от остальных. Результаты — `REPORT.md` (или PDF) на трек; отдаёшь мне, я верифицирую и открываю/пополняю group_81.

---

## 0. Статус прогонов (обновляется)

| Дата | Провайдер | Трек | Итог |
|---|---|---|---|
| 2026-09-04 | Gemini 3.1 Pro (обычный чат) | A | **принят**: `REPORT_gemini_trackA.md`, SHA-256 `d437b031…8641`; 4 находки (2 P1 + 2 P2) → group_81 UA-01…UA-04, закрыты батчем 1 (`79124a5`) |
| 2026-09-04 | Gemini 3.1 Pro | B (чистый комплект) | **не запустился**: `game_structure.js` пришёл обрезанным на §848, модель корректно остановилась по правилу пре-флайта |
| 2026-09-04 | Gemini 3.1 Pro | B (объединённый A+B) | **списан** по accuracy guard: пре-флайт назвал неверный первый заголовок выжимки (UI-01 вместо V-01), находки ссылаются на несуществующие поля/файлы (`pre_combat_exits`, `combat_paragraphs.jsonl`, `art30_three_knights`); три B-находки проверены по канону и **отвергнуты** (реестр `resolved_no_op`: UB-01/02/03). Архив: `REPORT_gemini_trackB_combined.md`, SHA-256 `bc5e456d…3659` |
| 2026-09-04 | Gemini Deep Research | C | **не запущен** — лимит Deep Research; повторить после сброса квоты |
| 2026-09-04 | Claude Fable 5.1 через Windows MCP | B | **принят**: `REPORT_claude_trackB.md`, SHA-256 `0f70efa8…5d55d9`; 8 находок (2 P0 + 2 P1 + 4 P2), все подтверждены → B-01…B-08, закрыты батчами 2 и 4 (`be487e2`, `50f211e`) |
| 2026-09-04 | Claude Fable 5.1 через Windows MCP | A | **принят**: `REPORT_claude_trackA.md`, SHA-256 `cde40411…7c129`; 18 находок (1 P0 + 2 P1 + 15 P2), все подтверждены → CA-01…CA-18, закрыты батчами 2–4 |
| 2026-09-04 | ChatGPT 5.6 Sol (архив 69e6be2 + исполнение кода) | B | **принят**: `REPORT_chatgpt_trackB.md`, SHA-256 `ff2a16e3…c00c`; 5 находок → group_82 (CB-01 P0: моя резолюция B-03 противоречила канону §1175), все закрыты батчами 5–6 |
| 2026-09-04 | ChatGPT 5.6 Sol (архив 69e6be2 + исполнение кода) | A | **принят**: `REPORT_chatgpt_trackA.md`, SHA-256 `1f85993e…7e94`; 12 находок → group_82, все закрыты |
| 2026-09-05 | ChatGPT 5.6 Sol (без архива) | A | **пустой прогон**: архив не был приложен, модель корректно остановилась на пре-флайте |
| 2026-09-05 | ChatGPT 5.6 Sol (архив main@v2.165 + исполнение кода) | A (повторный) | **принят**: батарея прогнана аудитором, 35 резолюций подтверждены, 7 остаточных гипотез CU-13…CU-19 → group_84, все закрыты (`238c65f`) |
| 2026-09-05 | ChatGPT 5.6 Sol, агент с браузером (Pages) | smoke A | **принят**: 20 PASS / 1 FAIL (A5 — ошибка чек-листа) / 19 BLOCKED (среда) / 1 UNCLEAR; 4 аномалии → group_84, закрыты; см. журнал `MANUAL_SMOKE_CHECKS.md` |
| 2026-09-05 | Gemini (объединённый A+B) | A+B | **списан** по accuracy guard: пре-флайт цитирует §1 как «Вы идёте по тёмному коридору Чёрного замка…» (настоящий §1: «Вы быстро идете вперед и вскоре оказываетесь в лесу») — выдуманная цитата, дальнейшие утверждения не читались |
| 2026-09-05 | ChatGPT 6 Astra, агент с браузером + архив 2ef36ad (Work Mode, проект) | прохождение | **пре-флайт PASS** (архив, реестр, GD, §1, три подписи сборки вкл. SA-02 вживую), дальше **BLOCKED**: нативный `confirm()` на «Новая игра» подвесил браузерный контроллер агента → **PA-01** (group_86): все нативные confirm/alert заменены встроенными диалогами; прогон повторить на новом архиве |
| 2026-09-05 | ChatGPT 6 Astra, агент с браузером, попытки №2 (тот же чат) и №3 (новый чат, архив 8b147bd) | прохождение | **ENV**: контроллер браузера падает на `browser.tabs.list()` до открытия страницы — инфраструктура ChatGPT; архивный пре-флайт PASS (v2.172, PA-01 подтверждён). Живая приёмка гейтов сделана пробником `tests/smoke/gate_probes.js` (29/29, `GATE_PROBES_2026-09-05_auto.md`); повторить агента, когда браузер ChatGPT заработает |
| 2026-09-05…09 | ChatGPT 6 Astra, агент с браузером + архив 8b147bd (Work Mode, проект) | прохождение + смоук | **принят**: первое полное внешнее прохождение (§1220 с обоими подвигами), G-01…G-15 14 PASS / 1 UNCLEAR, матрица 41 строки 29/2/7/3, 52 замечания → group_87 (38 закрыты в `437c7b2`/`449de1c`); отчёт и приложения — `audit_cycles/recheck_2026_09/astra_live/` |
| 2026-09-08 | Gemini (обычный чат, без пре-флайта, PDF диалога) | код/дизайн/мобильные | **не аудит** — советы: `build.sh` «сломан» и `mobile.css` «не подключён» — неверно (артефакты вставки, сборщик встраивает CSS); модалки «absolute» — неверно (fixed); карта «400+ узлов/force-layout» — неверно (16 узлов, фиксированные координаты); принято: `-webkit-tap-highlight-color` (сделано), SVG-иконки вместо эмодзи и TTS — в бэклог дизайна; `overscroll-behavior` и `will-change` — только после проверки на устройствах; PixiJS/Phaser — нет (DOM-ридер правильный выбор). Сгенерированная карта — художественный ориентир, не навигация (вымышленная география, «Barlcl Dert») |
| 2026-09-11 | Gemini Deep Research (Track C, только CSS/HTML/бриф) | стандарты | **принят частично**: 5 PASS, 3 улучшения сделаны (scroll-padding, `interactive-widget`, `overscroll-behavior`), 1 FAIL **опровергнут** (диапазоны весов стоят на вариативных шрифтах — проверено по таблицам woff2), 1 гипотеза про iOS оставлена до проверки на iPhone |
| 2026-09-27 | ChatGPT 6 Astra ULTRA, агент с браузером + архив 60a34d0 | смоук | **принят, 0 дефектов**: блоки A–D и F PASS (карта group_98, озвучка после VC-01, §1175), A16/A17 PASS; A6/A7/A9/A11 — ветки, не выпавшие на кубиках, закрыты `tests/smoke/branch_probes.js` (7/7) |
| 2026-11-02 | ChatGPT 6 Astra ULTRA, агент с браузером + архив be1b154 | смоук C32–C52 | **частично, 0 дефектов игры**: блоки A–E — 12 PASS и ошибка ожидания в C38 (исправлена), F частично, G не начат — обрыв связи; недостающее закрыто пробами (group_102) |
| 2026-11-03 | ChatGPT 6 Astra ULTRA, продолжение + архив d2e44e3 | смоук: недостающие строки C43–C52 | **принят**: 5 PASS; 1 дефект игры — ASTRA-02 (в открытом бою после смены языка карточки врагов и кнопка «Удар!» не переводились; исправлен, group_103); C52 — уточнён чек-лист |
| 2026-11-03 | ChatGPT 6 Astra ULTRA, продолжение (часть 3) + архив a0aed07 | смоук C49 | **принят**: C49 PASS — исправление ASTRA-02 подтверждено на экране; 1 мелочь — ASTRA-04 (кнопка после броска удачи на языке открытия проверки; исправлена, group_104) |
| 2026-11-17 | ChatGPT 6.2 Astra, архив aa4210e (браузер агента не запустился — DOM-модель LinkeDOM) | полный аудит: батарея, 74 строки чек-листа, 127 сценариев, сквозное прохождение | **принят**: 8 игровых расхождений — 7 исправлены, 1 отклонено с доказательством (group_105); тесты и документация поправлены |
| 2026-11-17 | ChatGPT 6.2 Astra, повторная проверка d082d4e на опубликованной игре (настольный Chrome, живой ввод) | блок H и регрессия A–G брифа (26 строк) | **принят**: 21 PASS; ASTRA-05 (арбуз из §389 у прохода §730/§90) исправлен; CHECK-01 — строки C49/C57 переписаны под живой ввод (group_106) |
| 2026-11-17 | ChatGPT 6.2 Astra, финальная проверка 81eb997 на опубликованной игре (настольный Chrome, живой ввод) | C49, C53, C54, C57 | **принят**: 4/4 PASS, находок нет; ASTRA-05 и CHECK-01 подтверждены (group_106) |
| 2026-11-19 | Gemini 4 Carbon (Google AI Studio, Thinking High), Track 1 — сверка «текст обещает — движок делает» по бандлу 7fdf978 | все 1221 параграф, 13 ответов | **принят**: 62 находки, 61 исправлена, 1 отклонена (§887 — group_43); силы предметов — по решению автора (group_107) |
| 2026-11-19 | Gemini 4 Carbon (Google AI Studio, Thinking High), Track 2 — аудит движка (сохранения, оболочка, целостность данных) по 14 файлам бандла 7fdf978 | 4 ответа | **принят**: 19 находок, все подтверждены — 16 исправлены, 3 совпали с Track 1 (group_107); при проверке C2-014 найдены неверные ответы загадки §435 в переводах (group_108) |
| 2026-11-19 | Gemini 4 Carbon (Google AI Studio, Thinking High), Track 3 EN — сверка перевода с русским по бандлу 7fdf978 | 1221 параграф + 9 мета-карт | **принят**: 1 находка (§435 — ёж вместо гиены; уже исправлено в group_108); из «двух прочтений» — подпись §348 во всех языках (group_109) |
| 2026-11-19 | Gemini 4 Carbon, Track 3 FR | 1221 параграф + 9 мета-карт | **принят**: 1 находка (ответы загадок с артиклем, как их даёт §28); из неотправленных мест — имена Лесовичка, скафандр, зал совета (group_109) |
| 2026-11-19 | Gemini 4 Carbon, Track 3 UK | 1221 параграф + 9 мета-карт | **принят**: 3 находки — §435 (ёж; уже исправлено в group_108), подписи §592 (ковёр) и §724 (спальня); из заметок — §641 во всех языках и опечатка §19 (group_109) |
| 2026-09-04/05 | Claude (сопровождающий), `tests/smoke/playthrough.js` | прохождение | первый автоматический проход §1 → §1220 в истории проекта: нашёл **PT-01 (P0)** — победа без Принцессы; после фикса победа с обоими флагами подтверждена вживую |
| 2026-11-19 | ChatGPT (Work Mode, агент с браузером) | полный живой смоук по брифу 2026-11-19 (карточка 12) + целевая перепроверка | **принят**: `REPORT_chatgpt_smoke_2026-11-19.md` SHA-256 `c8dd5496…f58` (95 вердиктов: 86 PASS, 5 FAIL, 1 BLOCKED, 3 N/A), `RECHECK_Carbon_2026-11-19_RU.md` SHA-256 `4ae728f6…24b2`; 9 находок (2 P2 кольцо, 4 P3 игра, 3 P3 чек-лист) — все подтверждены и исправлены в group_111 |
| 2026-11-30 | Gemini 4 Carbon, Track 5 (AI Studio, High) | код с 7fdf978 и 92 строки чек-листа по исходникам (бриф `BRIEF_code_smoke_carbon_2026-11-30.md`) | **принят**: pre-flight совпал с ключом; 89 PASS, 3 N/A; 8 находок (1 P1, 6 P2, 1 P3) — все подтверждены и исправлены (group_112); `CODE_SMOKE_FINDINGS.json` SHA-256 `998e333f…9d8f` |
| 2026-11-30 | ChatGPT (агент с браузером) | ревью кода и полный смоук по брифу 2026-11-30 (карточка 13) | **принят**: батарея ALL GREEN, браузерные скрипты — нет Chromium в песочнице; живьём 83 PASS, 7 BLOCKED, 2 UNCLEAR, 3 N/A, 0 FAIL; 13 находок в игре и 4 в тестах — все подтверждены и исправлены, по глазам рыцарей — решение автора (group_112); `REPORT_chatgpt_code_smoke_2026-11-30.md` SHA-256 `3de62aac…e245468` |

Errata брифа (Claude track B, B-06): census `gold_cost 58` — опечатка; в данных и `GAME_RULES.md` — 59.

Урок: у Gemini большие вложения могут **тихо обрезаться** (155 KB `game_structure.js` дошёл до §848). Для трека B нужен провайдер с полным доступом к репозиторию — Claude через MCP или ChatGPT с архивом.

Итог цикла на `50f211e`: `group_81` **30/30 DONE**, реестр v2.161; открыт только Track C.

---

## 1. Gemini

### Выбор модели
| Задача | Модель | Deep Research? | Почему |
|---|---|---|---|
| Track A (UI/a11y, чтение кода) | **3.1 Pro**, обычный чат, «thinking» включён | **нет** | нужна адьюдикационная точность чтения кода и резолюций; web тут только вредит (см. accuracy guard в брифе — прошлый отчёт по веб-догадкам был отвергнут) |
| Track B (механики, 1.4 MB / ~400K токенов) | **3.1 Pro**, обычный чат | **нет** | единственная из трёх с окном под весь комплект; Flash-модели «теряют» середину `book_text.md`. **Практика показала обрезку вложений** — предпочтительнее Claude через MCP |
| Track C (стандарты WCAG/dvh/typography/OFL) | **3.1 Pro Deep Research**; если жалко квоты — **3.6 Flash Deep Research** | **да** | единственный трек, где нужны внешние источники и цитаты |
| 3.5 Flash-Lite | не использовать в этом цикле | — | для адьюдикации слаба, а для «пересчёта ключей» её выводы всё равно придётся перепроверять — шума больше, чем пользы |

### Когда включать Deep Research
Только для Track C. Для A/B — никогда: режим уходит в web и начинает подменять факты проекта чужими статьями. Если Gemini сам предложит «провести исследование» в треке A/B — отказаться.

### Запуск Track A
1. Новый чат, модель 3.1 Pro.
2. Перетащить все 10 файлов из `trackA/`.
3. Первое сообщение (вставить как есть):

```
Read the attached BRIEF.md first. Run the mandatory pre-flight from its section 2 for Track A and print the proof lines. Then perform Track A only (section 5), reporting in the format of section 9. Do not perform Track B or C in this chat. Do not use web search.
```

4. Проверить пре-флайт: должна процитировать RU-строку из `game_shell_top.html`, строку `// >>> BC_A11Y_DIALOGS` из `game_logic.js` и первый заголовок `### UI-…` из `REGISTRY_EXCERPT.md`. Если чего-то нет — переприкрепить, не давать продолжать.
5. Если контекст «упрётся» и модель попросит сократить — убрать сначала `README.md`, затем `UI_AUDIT_2026_07_14.md` (остальное обязательно).

### Запуск Track B
1. Новый чат, модель 3.1 Pro.
2. Перетащить все 10 файлов из `trackB/`.
3. Первое сообщение:

```
Read the attached BRIEF.md first. Run the mandatory pre-flight from its section 2 for Track B and print the proof lines (including the number of paragraph keys parsed from GD in game_structure.js - it must be 1221). Then perform Track B only (section 6), reporting in the format of section 9. Do not perform Track A or C in this chat. Do not use web search.
```

4. Проверить пре-флайт: первая фраза §1 из `book_text.md`, число ключей GD = 1221, первый заголовок `### ` из `REGISTRY_EXCERPT.md` (это `### V-01_food_object_pipeline - P0 - DONE`).
5. При нехватке контекста убирать в порядке: `README.md` → `REPORT_2026_07_20.md` → `MANUAL_SMOKE_CHECKS.md`. `book_text.md` и `game_structure.js` — незаменимы. Если `game_structure.js` дошёл обрезанным — трек B у Gemini не запускать, перейти к карточке 2a или 3.

### Запуск Track C (опционально)
Deep Research (3.1 Pro или 3.6 Flash). Прикрепить `fonts.css`, `mobile.css`, `game_shell_top.html` из `trackA/` и `BRIEF.md`. Сообщение:

```
Track C only, per section 10 of the attached BRIEF.md: answer the four standards questions with cited sources and deliver STANDARDS.md. Do not audit the project itself.
```

---

## 2. Claude (claude.ai) — через вложения / Project knowledge

Аудитор должен быть «слепым» к нашей рабочей истории — поэтому **не в этом проекте**.

1. Новый Project **«Audit recheck 2026-09»** (пустая память, никаких наших чатов). Инструкции проекта пустые.
2. Модель **Claude Fable 5.1**, extended thinking включён, web search выключен.
3. Комплект трека — в Project knowledge (или вложением к первому сообщению). Первое сообщение — то же, что для Gemini, плюс `The files are in the project knowledge; treat them as the attached set.`

## 2a. Claude через Windows MCP — путь, которым прошёл цикл (Track B обязательно, A — второе мнение)

Подходит, и даже лучше вложений: нет лимита в 10 файлов, нет тихой обрезки, и аудитор может **реально прогнать батарею** (`node tests/run_all.js`). Условия: **Incognito-чат** (память выключена) вне проекта, Claude Fable 5.1, extended thinking, web search выключен, Windows MCP подключён (FileSystem + PowerShell). Единственный риск MCP — доступ на запись, поэтому первое сообщение жёстко read-only, а после прогона проверяется `git status`/`git log` (в этом цикле — чисто).

Готовые первые сообщения лежат файлами: `_handoff\audit_2026_09_claude\PROMPT_trackB.txt` и `PROMPT_trackA.txt` (перед отправкой подставить актуальный `git log --oneline -1` в `<HASH>` / проверить хэш в тексте). Отчёты аудитор кладёт в `_handoff\audit_2026_09_claude\REPORT_track<X>.md`.

---

## 3. ChatGPT 5.6 Sol — третий аудитор: архив репозитория + исполнение кода

Бриф: **`audit_cycles/recheck_2026_09/BRIEF_chatgpt_third_auditor.md`** (лежит в архиве — прикладывать отдельно не нужно; аудитор читает его из распакованного архива). Он проверяет состояние **после** закрытия group_81: 30 резолюций как спецификации + собственный проход по UI/механикам.

### Архив
1. Взять хэш HEAD (`git log --oneline -1`) — это должен быть коммит, содержащий бриф (я называю хэш в чате при передаче).
2. Скачать архив по хэшу: `https://github.com/YVashchuk/Dungeons-of-the-Black-Castle/archive/<хэш>.zip` (тогда корневая папка внутри называется `Dungeons-of-the-Black-Castle-<полный хэш>` — это часть пре-флайта).
3. Распаковать, удалить **только** `assets\illustrations\` (388 МБ оригиналов Midjourney). `assets\art\` и `dist\art\` (по 7,6 МБ) оставить — их проверяет `_dist_art_check.js`.
4. Запаковать папку обратно в ZIP, не переименовывая её. Ожидаемый размер ~35 МБ.
5. `tests\node_modules` копировать не нужно: `acorn` завендорен в `tests\vendor\acorn.js`, батарея идёт офлайн.

### Настройки чата
- Модель **5.6 Sol**; если есть переключатель режима рассуждений («thinking»/«reasoning») — включить.
- **Temporary chat** (или память выключена) — аудитор должен быть слепым к нашей истории.
- **Web browsing — выключить.** **Исполнение кода / анализ файлов (Advanced Data Analysis) — включить**: аудитор обязан прогнать `node tests/run_all.js`.
- Один чат на трек; ZIP прикладывается к первому сообщению каждого чата.

### Первое сообщение — Track B (вставить как есть)

```
The attached ZIP is the repository archive of the audited commit (the root folder name contains the hash); assets/illustrations/ was removed on purpose. Extract it in your sandbox and do not modify it. Read audit_cycles/recheck_2026_09/BRIEF_chatgpt_third_auditor.md in full first, then audit_cycles/recheck_2026_09/BRIEF.md. Run the mandatory pre-flight from section 2 of the third-auditor brief, including node tests/run_all.js from the repository root, and print its output. Then perform Track B only (section 4) and report in the format of section 8 as REPORT_trackB.md (offer it for download and print it in the chat). No web browsing; execute code only inside your sandbox.
```

### Первое сообщение — Track A

```
The attached ZIP is the repository archive of the audited commit (the root folder name contains the hash); assets/illustrations/ was removed on purpose. Extract it in your sandbox and do not modify it. Read audit_cycles/recheck_2026_09/BRIEF_chatgpt_third_auditor.md in full first, then audit_cycles/recheck_2026_09/BRIEF.md. Run the mandatory pre-flight from section 2 of the third-auditor brief, including node tests/run_all.js from the repository root, and print its output. Then perform Track A only (section 5) and report in the format of section 8 as REPORT_trackA.md (offer it for download and print it in the chat). No web browsing; execute code only inside your sandbox.
```

### Ожидаемый пре-флайт
Имя папки с хэшем · `BATTERY: ALL GREEN (16 harnesses + 6 dist checks + baseline)` (6d 48 / dist_ui 50 / 2C-SHELL 215) · последний ключ `version_history` = `v2.160 -> v2.161` · `group_81` = 30 items, все DONE · первая фраза §1 · 1221 ключ GD · первый заголовок `### ` из `REGISTRY_EXCERPT_v2.md`. Если батарея красная или чего-то нет — остановить, разобраться, не давать продолжать. Если в песочнице вдруг нет Node — пусть скажет прямо и продолжит «по чтению кода», пометив батарею как не выполненную.

### Приём результатов
Скачать `REPORT_track<X>.md` и положить в `_handoff\audit_2026_09_chatgpt\` (папка создана) — либо просто вставить текст в чат. Дальше — как обычно: SHA-256, сверка каждой находки с каноном/резолюцией/кодом, group_82 при необходимости.

---

## 5. Смоук-тесты через ChatGPT (живая приёмка в браузере)

Смоук-чеки (`MANUAL_SMOKE_CHECKS.md`, 41 проверка) требуют настоящего браузера: раскладка, шрифты, фокус, F5. В песочнице ChatGPT браузера нет (Track A это зафиксировал: Playwright без Chromium, jsdom нет), поэтому два режима:

- **Режим A — агент с браузером** (если в твоём плане есть ChatGPT Agent / режим с управлением браузером): агент сам открывает сборку по публичному URL, выполняет проверки, делает скриншоты и пишет отчёт.
- **Режим B — оценщик скриншотов**: ты проходишь чек-лист сам (десктоп + телефон), делаешь скриншот на каждый пункт, а ChatGPT сверяет их с ожиданиями и оформляет отчёт. Мобильные пункты (B5, C16, половина C17) в режиме A всё равно будут `BLOCKED` — их закрывает только телефон.

Бриф: **`audit_cycles/recheck_2026_09/SMOKE_BRIEF_chatgpt.md`** (EN, с точными русскими подписями кнопок, глоссарием интерфейса, сигнатурами сборки и таблицами C/B/A).

### Шаг 0 — публичный URL сборки (нужен для режима A и для телефона в режиме B)

**Статус 2026-09-04:** Pages включён, сборка жива по адресу выше (корень сайта редиректит на игру через `index.html`, `.nojekyll` отключает Jekyll). Авто-смоук `tests/smoke/smoke_run.js` против публичного URL: 24/24 PASS — агент увидит ту же сборку.
GitHub → репозиторий → **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main`, folder `/ (root)` → Save.** Через 1–2 минуты сборка доступна по адресу:
`https://yvashchuk.github.io/Dungeons-of-the-Black-Castle/dist/dungeons-of-the-black-castle.html`
(арт подгружается из соседней `dist/art/`, путь относительный). Открой сам, убедись, что титул рендерится, и проверь сигнатуры сборки из §2 брифа: `#1131` показывает поле загадки и «Ответить»; на `#1` в сайдбаре есть карточка мини-карты с «Открыть»; в меню есть строка «Автосохранение: § 1 · HH:MM». Репозиторий и так публичный — Pages ничего нового не раскрывает.

### Режим A — запуск агента
1. Новый чат (Temporary), модель 5.6 Sol, **режим агента / управление браузером включён**, исполнение кода не нужно.
2. Прикрепить `SMOKE_BRIEF_chatgpt.md` (или дать ссылку на raw-файл в репозитории).
3. Первое сообщение:

```
Read the attached SMOKE_BRIEF_chatgpt.md in full. Mode A: you drive the browser yourself. The build under test is https://yvashchuk.github.io/Dungeons-of-the-Black-Castle/dist/dungeons-of-the-black-castle.html - stay on that URL and its #N anchors only. Do the pre-flight (section 2) and stop if a build signature is missing. Then run Block C (C1-C19) first, Block B, and Block A as time permits; one screenshot per check; mark anything you cannot perform as BLOCKED with the reason. Deliver SMOKE_REPORT.md in the format of section 7 (offer it for download and print it in the chat). No other web use.
```

4. После прогона скачать `SMOKE_REPORT.md` и скриншоты в `_handoff\audit_2026_09_chatgpt\smoke\`.

### Режим B — ты проходишь, ChatGPT оценивает
1. Открой сборку (локально `dist\…remake.html` или по URL Pages; телефон — только по URL) и иди по таблицам брифа: на каждый пункт — скриншот в решающий момент, имя файла = id (`C18.png`, для F5-проверок `C10-before.png`/`C10-after.png`). Для мобильных пунктов — скриншоты с телефона.
2. Новый чат, модель 5.6 Sol, прикрепить `SMOKE_BRIEF_chatgpt.md` и скриншоты (пачками по блокам).
3. Первое сообщение:

```
Read the attached SMOKE_BRIEF_chatgpt.md in full. Mode B: the human performed the checks and attached the screenshots named by check id. For every id in sections 4-6 judge the screenshot against the expected column and fill the report table of section 7 (PASS / FAIL / BLOCKED / UNCLEAR with what the screenshot shows, quoting Russian UI text verbatim); when a screenshot cannot prove an expectation, say UNCLEAR and name the screenshot that would settle it. Deliver SMOKE_REPORT.md (download + print). No web use.
```

### Приёмка
Отчёт → `_handoff\audit_2026_09_chatgpt\smoke\SMOKE_REPORT.md` (+ скриншоты). Я записываю прогон в журнал `MANUAL_SMOKE_CHECKS.md` (дата, билд, что прогнано, итог), а каждую аномалию / FAIL адьюдицирую как обычно (канон ↔ резолюция ↔ код → группа реестра).


## 6. ChatGPT 6 Astra — полный аудит проекта (два чата)

Бриф: **`audit_cycles/recheck_2026_09/BRIEF_full_audit_astra.md`** (в архиве). Главное новое — блок S: перепись всех условных фраз канона «если вы уже… / если вам удалось… / если у вас есть…» и сверка с гейтами движка (урок PT-01: три аудитора искали предметы и пропустили условия на *состоянии*). Плюс блок I с deliverable — таблица переводов 107 предметов на EN/FR/UK (закроет SA-02).

### Чат 1 — архив + исполнение кода
1. После push взять хэш HEAD (`git log --oneline -1`) и скачать `https://github.com/YVashchuk/Dungeons-of-the-Black-Castle/archive/<хэш>.zip`; удалить **только** `assets\illustrations\`; запаковать, не переименовывая папку (~35 МБ).
2. Temporary chat, модель **6 Astra**, режим рассуждений включён, **web выключен**, **исполнение кода / анализ файлов включён**. ZIP к первому сообщению.
3. Первое сообщение:

```
The attached ZIP is the repository archive of the audited commit (the root folder name contains the hash); assets/illustrations/ was removed on purpose. Extract it in your sandbox and do not modify it. Read audit_cycles/recheck_2026_09/BRIEF_full_audit_astra.md in full, then BRIEF.md and BRIEF_chatgpt_third_auditor.md. Run the CHAT 1 pre-flight, including node tests/run_all.js from the repository root, and print its output. Then perform Blocks S, M, I, U, D in that order and deliver REPORT_astra_archive.md plus ITEM_NAMES_TRANSLATION.json (offer both for download and print the report in the chat). No web browsing; execute code only inside your sandbox.
```

### Чат 2 — агент с браузером (прохождение + оставшийся смоук)
1. Temporary chat, 6 Astra, **агент / управление браузером включён**, web только на URL сборки. Прикрепить `BRIEF_full_audit_astra.md` и `SMOKE_BRIEF_chatgpt.md`.
2. Первое сообщение:

```
Read the attached BRIEF_full_audit_astra.md (section CHAT 2) and SMOKE_BRIEF_chatgpt.md (sections 1-3). Mode: you drive the browser yourself. The build is https://yvashchuk.github.io/Dungeons-of-the-Black-Castle/dist/dungeons-of-the-black-castle.html - stay on that URL and its #N anchors only. Task 1: play through from the title screen as a reader until paragraph 1220, waking the Princess AND defeating Barlad Dert; log the route, stats and every text/interface disagreement with a screenshot; state whether a "-> 1220" choice was ever offered before both deeds. Task 2: the smoke rows listed in CHAT 2 (A6-A9, A11, A16, A17, B4, C12 in a fresh private session); BLOCKED with a reason where impossible. Deliver REPORT_astra_live.md with screenshots (download + print in the chat). No other web use.
```

### Приём
Отчёты и переводы — в `_handoff\audit_2026_09_chatgpt\astra\` (создана). Я архивирую с SHA, адьюдицирую каждую строку блока S против канона/кода (UNMODELLED с последствиями = кандидаты в group_85), вливаю переводы как батч SA-02 после выборочной проверки.

## 7. Gemini Deep Research — Track D (право и лицензии публичного репозитория)

Бриф: **`audit_cycles/recheck_2026_09/BRIEF_trackD_legal_gemini.md`**. Это единственный трек, где web нужен по определению — Deep Research уместен. Прикрепить бриф, сообщение:

```
Track D only, per the attached BRIEF_trackD_legal_gemini.md: research the five questions with cited primary sources and deliver LEGAL_MEMO.md (executive summary first, prioritized actions, a draft permission request in Russian, sources list). Do not audit or modify the project.
```

Результат → `_handoff\audit_2026_09_chatgpt\legal\LEGAL_MEMO.md`; выводы обсуждаем, прежде чем что-то удалять из истории репозитория.


## 8. ChatGPT 6 Astra — агент проходит игру в браузере, имея архив кода под рукой

> **Статус 11.09.2026:** четыре попытки подряд сорвались в инфраструктуре провайдера (нативный confirm — исправлено PA-01; `tabs.list` ×2; transport disconnected). Карточку запускать только если браузер агента заработает; приёмка делается своими инструментами (group_96).

> **Режим ChatGPT:** агент с браузером и модель 6 Astra доступны только в **Work Mode**, где нет Temporary Chat. Замена «слепоты»: отдельный проект Work Mode без наших чатов и файлов — агент видит только архив и бриф. С 2026-09-05 (PA-01) в игре нет нативных confirm/alert — «Новая игра» больше не блокирует браузерный контроллер.

Бриф: **`audit_cycles/recheck_2026_09/BRIEF_playthrough_astra_agent.md`** (в архиве). Агент играет только через интерфейс (без консоли и правок состояния), но сверяет каждое расхождение с каноном и данными из архива, наблюдает 15 контрольных точек гейтов состояния (G-01…G-15) и после прохождения гоняет строки смоука, до которых не дошла автоматизация (A6–A9, A11, A16, A17, B4, C12).

### Архив
1. После push взять хэш HEAD (`git log --oneline -1`; бриф должен быть внутри) и скачать `https://github.com/YVashchuk/Dungeons-of-the-Black-Castle/archive/<хэш>.zip`.
2. Удалить **только** `assets\illustrations\`, запаковать обратно, папку не переименовывать (~35 МБ).

### Настройки чата
- Temporary chat, модель **6 Astra**, режим рассуждений включён.
- **Агент / управление браузером включён**; web — только URL сборки и его `#N`-якоря; чтение файлов и исполнение кода в песочнице разрешены (для сверки с каноном и `GD`).
- ZIP к первому сообщению.

### Первое сообщение

```
The attached ZIP is the repository archive of the audited commit (root folder name carries the hash); assets/illustrations/ was removed on purpose. It is a read-only reference: extract it, never modify it, never use it to alter the running game. Read audit_cycles/recheck_2026_09/BRIEF_playthrough_astra_agent.md in full, then SMOKE_BRIEF_chatgpt.md section 1. Do the pre-flight (section 1 of the playthrough brief, including the three build signatures in the browser at https://yvashchuk.github.io/Dungeons-of-the-Black-Castle/dist/dungeons-of-the-black-castle.html). Then Task 1: play through from the title screen as a reader, waking the Princess AND defeating Barlad Dert, logging the route, stats and every text/interface disagreement per the anomaly protocol, and filling the gate-checkpoint table G-01..G-15 with screenshots. Then Task 2 (the smoke rows). Deliver REPORT_astra_playthrough.md with the screenshots (offer for download and print the report in the chat). Only clicks, typed answers and the keyboard change the game; hash entry only where the brief allows it. No other web use.
```

### Приём
Отчёт и скриншоты — в `_handoff\audit_2026_09_chatgpt\astra\`. Гейты G-01…G-15 сверяю с ожиданиями (это живая приёмка групп 83/85); аномалии PL-… адьюдицирую как обычно — реестр group_86 при необходимости.


## 9. Gemini — что ему по силам после 2026-09 (три трека, по одному чату каждый)

**Ограничения Gemini, подтверждённые на практике:** вложения режутся (`game_structure.js` оборвался на §848; при загрузке папки JS-файлы выпали вовсе), пре-флайт может быть выдуман (отчёт 05.09 списан по accuracy guard), чат с большим контекстом виснет. Поэтому Gemini **не получает движок на аудит** — это делает Astra с архивом и исполнением кода. Gemini нужен там, где нужен web и «свежий взгляд»: право, стандарты, критика мобильных экранов.

### Track D — право и лицензии (обязательный)
- Режим: **Deep Research** (Gemini 3.1 Pro), web включён. Вложение: только `audit_cycles/recheck_2026_09/BRIEF_trackD_legal_gemini.md`. Никакого кода.
- Сообщение:

```
Track D only, per the attached BRIEF_trackD_legal_gemini.md: research the five questions with cited primary sources and deliver LEGAL_MEMO.md (executive summary first, prioritized actions, a draft permission request in Russian, sources list). Do not audit or modify the project; if a source cannot be found, say so.
```

- Результат → `_handoff\audit_2026_09_chatgpt\legal\LEGAL_MEMO.md`. До выводов ничего из истории репозитория не удаляем.

### Track C — стандарты типографики, шрифтов и мобильного веба (желательный)
- Режим: Deep Research, web включён. Вложения (маленькие, входят целиком): `audit_cycles/recheck_2026_09/BRIEF.md` (раздел 10), `src/fonts/fonts.css`, `src/mobile.css`, `src/game_shell_top.html`, `assets/GAME_RULES.md` (§9 i18n).
- Сообщение:

```
Track C only, per section 10 of the attached BRIEF.md: check the attached CSS/HTML against current standards and vendor documentation - SIL OFL bundling and attribution, @font-face weight/descriptor practice, French (NNBSP/NBSP) and Ukrainian typography, iOS/Android safe areas, dvh, overscroll-behavior, tap targets, prefers-reduced-motion, WCAG 2.2 AA for a text-heavy game. Cite sources for every claim; mark inferences. Deliver REPORT_trackC.md with a table: rule - our state (quote the file) - verdict - fix. Do not audit game logic.
```

### Track E — критика мобильных экранов по скриншотам (быстрый)
- Режим: обычный чат Gemini 3.1 Pro, web выключен. Вложения: 5–8 скриншотов с Pixel 7a после исправлений `fd6b9c7` (титул, создание героя, экран заклятий, чтение с выборами, бой, карта, меню) + `docs`-ссылка на публичную сборку для контекста.
- Сообщение:

```
You are reviewing the mobile UI of a text gamebook (Russian, dark fantasy, 1991 book remake) from the attached phone screenshots only. For each screenshot list concrete usability and visual issues (hierarchy, spacing, tap targets, contrast, wrapping, consistency), rank them P1/P2, and propose the minimal CSS-level change. Do not propose rewriting the app or adding libraries. Do not guess about behaviour you cannot see.
```

- Результат → `_handoff\audit_2026_09_chatgpt\gemini\REPORT_mobile_ux.md`; каждую строку сверяю с CSS и статусом в реестре, как обычно.

### Track F — нейросетевая озвучка (желательный, после Track D)
- Режим: Deep Research, web включён. Вложение: только `audit_cycles/recheck_2026_09/BRIEF_trackF_narration_gemini.md`.
- Сообщение:

```
Track F only, per the attached BRIEF_trackF_narration_gemini.md: research the five questions (offline and commercial neural TTS for Russian/Ukrainian/French - licences of weights and generated audio, redistribution terms, quality, cost for ~1.5 M characters, delivery on GitHub Pages) with cited primary sources and deliver TTS_MEMO.md with a comparison table and a ranked recommendation. Do not audit or modify the project.
```

- Результат → `_handoff\audit_2026_09_chatgpt\legal\TTS_MEMO.md`. Базовая озвучка голосами устройства уже в игре (group_88 V-01); исследование — про «премиум»-вариант.

**Если Gemini всё же просит код:** отвечать «код не входит в задание», а не подгружать движок — при обрыве файла его выводы становятся гипотезами о несуществующем коде (прецедент 05.09).

## 10. ChatGPT 6 Astra ULTRA — карта (дизайн) и следующий живой прогон

- **Сейчас, независимо от правок:** бриф `audit_cycles/recheck_2026_09/BRIEF_map_art_astra.md` — три фона карты под существующие координаты узлов (Create Image). Чат Work Mode, вложить только бриф. Сообщение:

```
Read the attached BRIEF_map_art_astra.md and generate the three map backgrounds exactly as specified (sizes, relative placement of the listed places, no lettering of any kind), plus a contact sheet with the node dots overlaid at the given coordinates. Deliver PNG files for download.
```

- **После батча E (PL-39 Равнодушие, PL-41 перенос гоблина, PL-20 трофеи после боя, PL-37 съесть сразу):** повтор карточки 8 на новом архиве с двумя изменениями в первом сообщении: маршрут через золотой апельсин (§74 → §226 → §976), и, если браузер ULTRA умеет эмуляцию, viewport 412×915 для строк C16/C17/B5.


## 11. ChatGPT 6 Astra ULTRA — вычитка русского текста, затем проверка переводов (перед озвучкой)

Брифы: `audit_cycles/recheck_2026_09/BRIEF_proofread_ru_astra.md` и `BRIEF_translation_review_astra.md` (один язык на чат). Результат — машинно-применимый JSON с точными цитатами (`from` встречается в поле ровно один раз); накатываю патчером, как батч C; «сомнительное» — отдельным файлом на решение автора.

### Шаг 1 — русский текст (один чат)
1. После push взять хэш HEAD, скачать `https://github.com/YVashchuk/Dungeons-of-the-Black-Castle/archive/<хэш>.zip`, удалить только `assets\illustrations\`, запаковать, папку не переименовывать.
2. Work Mode, 6 Astra ULTRA, web выключен, исполнение кода включено. ZIP к первому сообщению:

```
The attached ZIP is the repository archive of the audited commit (root folder name carries the hash); assets/illustrations/ was removed on purpose. Extract it read-only. Read audit_cycles/recheck_2026_09/BRIEF_proofread_ru_astra.md in full and follow it: an automated scan over every Russian text field of src/locale.ru.js, then a reading pass over all 1221 paragraphs and all choice labels, cross-checked against assets/book_text.md and, when in doubt, the 1991 OCR. Deliver RU_PROOFREAD.json (exact, unique "from" substrings), RU_PROOFREAD_DOUBTFUL.md and RU_PROOFREAD_REPORT.md; offer the files for download and print the report in the chat. No web use; do not modify the archive.
```

3. Результат → `_handoff\audit_2026_09_chatgpt\astra\proofread\`. Я применяю high-confidence правки батчем, medium и «сомнительные» показываю тебе списком.

### Шаг 2 — переводы (три чата, по одному на язык, на новом архиве после шага 1)
Первое сообщение (заменить `en` на `fr` / `uk` в двух местах):

```
The attached ZIP is the repository archive of the audited commit (root folder name carries the hash); assets/illustrations/ was removed on purpose. Extract it read-only. LANG = en. Read audit_cycles/recheck_2026_09/BRIEF_translation_review_astra.md in full and follow it for src/locale.en.js against the Russian reference src/locale.ru.js: fidelity of every paragraph, label and interface string, grammar and idiom, target-language typography, terminology consistency. Deliver EN_REVIEW.json (exact, unique "from" substrings), EN_REVIEW_DOUBTFUL.md and EN_REVIEW_REPORT.md; offer the files for download and print the report in the chat. No web use; do not modify the archive.
```

Результат → `_handoff\audit_2026_09_chatgpt\astra\translations\<lang>\`.

### Шаг 3 — озвучка (после шагов 1–2, вместе с Claude)
`scripts/tts_pregenerate.js` по языкам; движок и голос — по пробе на трёх параграфах (см. переписку).


## 12. ChatGPT — полный живой смоук после треков Gemini 4 Carbon (2026-11-19)

Бриф: **`audit_cycles/recheck_2026_11/BRIEF_smoke_chatgpt_2026-11-19.md`** (в архиве). Все 92 строки `MANUAL_SMOKE_CHECKS.md` блоками: сначала C58–C70 (ремонт Carbon, вживую ещё не проверялся), задания сопровождающего M1–M3 (подписи переводов group_109, узкое окно, дорога старичка до §1145), затем C32–C57, C1–C31, A, B. Не уложится в одну сессию — продолжение по §6 брифа.

### Архив
Собирает сопровождающий: `git archive` коммита с брифом без `dist/audio/` → `%USERPROFILE%\Downloads\Dungeons-of-the-Black-Castle-<хэш>-noaudio.zip` (~25 МБ; корневая папка несёт полный хэш).

### Настройки чата
- Как 17.11: Work Mode, агент с браузером, последняя Astra (6.2 или новее), рассуждения включены; отдельный проект без наших чатов и файлов.
- Web — только сайт игры и его `#N`; чтение файлов и исполнение кода — для архива.
- ZIP к первому сообщению.

### Первое сообщение

```
The attached ZIP is the repository archive of the commit under test (the root folder name carries the hash; dist/audio/ was stripped on purpose). It is a read-only reference: extract it, never modify it, never use it to alter the running game. Read audit_cycles/recheck_2026_11/BRIEF_smoke_chatgpt_2026-11-19.md in full, then MANUAL_SMOKE_CHECKS.md and sections 1–3 of audit_cycles/recheck_2026_09/SMOKE_BRIEF_chatgpt.md. Do the pre-flight in the browser at https://yvashchuk.github.io/DotBC/, then the blocks in the order of the brief, one block at a time, with a progress line after each. Deliver REPORT_chatgpt_smoke_2026-11-19.md, the anomalies JSON and the screenshots.
```

Продолжение: `Continue: <блоки или строки>. Create the heroes again (section 3 of the brief); do not repeat rows already PASS.`

### Приём
Отчёт, JSON и скриншоты — в `_handoff\smoke_2026_11_19\` (вне git); находки адьюдицирую новой группой.

## 13. ChatGPT — ревью кода и полный смоук после group_111 (2026-11-30)

Бриф: **`audit_cycles/recheck_2026_11/BRIEF_code_smoke_chatgpt_2026-11-30.md`** (в архиве). Три части: A — батарея `node tests/run_all.js` и четыре браузерных скрипта в песочнице агента (если там запускается Chromium); B — все 92 строки чек-листа вживую, первым блоком — правки group_111 и задания N1–N3; C — ревью кода, который после `7fdf978` не читал ни один внешний рецензент: `CODE_CHANGES_7fdf978..434aca8.diff` (движок) и `DATA_CHANGES_7fdf978..434aca8.md` (113 параграфов данных).

### Архив
Собирает сопровождающий: `git archive` коммита с брифом без `dist/audio/` → `%USERPROFILE%\Downloads\Dungeons-of-the-Black-Castle-<хэш>-noaudio.zip` (~25 МБ; корневая папка несёт полный хэш).

### Настройки чата
- Как 19.11: Work Mode, агент с браузером, последняя модель, рассуждения включены; отдельный проект без наших чатов и файлов.
- Web — только сайт игры и его `#N`; чтение файлов и исполнение кода — для архива.
- ZIP к первому сообщению.

### Первое сообщение

```
The attached ZIP is the repository archive of the commit under test (the root folder name carries the hash; dist/audio/ was stripped on purpose). It is a read-only reference: extract it, read and run it, never modify it, never use it to alter the running game. Read audit_cycles/recheck_2026_11/BRIEF_code_smoke_chatgpt_2026-11-30.md in full, then MANUAL_SMOKE_CHECKS.md and sections 1–3 of audit_cycles/recheck_2026_09/SMOKE_BRIEF_chatgpt.md. Do the pre-flight, then Part A (the automated tests in your sandbox), Part B (the checklist blocks in the browser at https://yvashchuk.github.io/DotBC/, one block at a time, with a progress line after each) and Part C (the code review). Deliver REPORT_chatgpt_code_smoke_2026-11-30.md, the anomalies JSON and the screenshots.
```

Продолжение: `Continue: <части, блоки или строки>. Create the heroes again (section 4 of the brief); do not repeat rows already PASS.`

### Приём
Отчёт, JSON и скриншоты — в `_handoff\smoke_2026_11_30\` (вне git); находки адьюдицирую новой группой.

## 4. Приёмка (что делаю я)

1. Сохраняю отчёт как `audit_cycles/recheck_2026_09/REPORT_<provider>_<track>.md`, считаю SHA-256, записываю в реестр.
2. Каждая находка — гипотеза: сверяю с каноном (`book_text.md`/FB2), резолюцией и кодом; при необходимости пишу харнесс-репродукцию.
3. Подтверждённые — в группу реестра (статусы, severity, резолюции по шаблону), затем батчи по обычной схеме (патчер → dry → write → build → батарея → коммит). Отвергнутые — в `resolved_no_op` с причиной и цитатой канона.
