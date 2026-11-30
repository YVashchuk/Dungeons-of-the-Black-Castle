"""Smoke-test path generator.

Reads src/game_structure.js (the GD object), builds a directed graph from
each paragraph's choices array, and computes BFS-shortest paths from §1
to a list of target paragraphs that need manual smoke-testing after the
recent backlog of commits.

Usage:
    python scripts/find_smoke_paths.py

Outputs a markdown file SMOKE_TEST_PATHS.md at repo root with one section
per smoke-test scenario. Each section lists the click-by-click sequence:
the player starts at §1, navigates through intermediate paragraphs, and
ends at the paragraph that needs verification.

Notes:
  - Some targets need TWO paths: one where the player has acquired a
    prerequisite item (e.g. visited §757 to get 'Целый меч'), and one
    where they have not. The script handles this via the
    'visit_required' field on each scenario.
  - Conditional choices (luck_type, combat_condition, inventory_condition,
    post_combat) are skipped when computing the basic graph — BFS treats
    only the unconditional choices as edges. Manual verification of
    conditional branches relies on the player following the basic
    navigation, then choosing the conditional option once at the target.
  - Paths are BFS-shortest, not necessarily 'canonical' — but they are
    valid in the graph sense and shorter than narrative routes.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import deque
from typing import Optional


# ─────────────────────────────────────────────────────────────────────────────
# Parsing src/game_structure.js into a Python dict
# ─────────────────────────────────────────────────────────────────────────────

def load_gd(repo_root: str) -> dict:
    """Load the GD object from src/game_structure.js."""
    path = os.path.join(repo_root, 'src', 'game_structure.js')
    with open(path, 'r', encoding='utf-8') as f:
        src = f.read()
    m = re.search(r"const\s+GD\s*=\s*(\{.*\})\s*;?\s*$", src, re.DOTALL)
    if not m:
        raise RuntimeError("Could not extract GD object from src/game_structure.js")
    return json.loads(m.group(1))


# ─────────────────────────────────────────────────────────────────────────────
# Graph construction
# ─────────────────────────────────────────────────────────────────────────────

def build_basic_graph(gd: dict) -> dict[int, list[tuple[int, str]]]:
    """For each paragraph, return list of (target, label) edges that are
    *unconditional* — no luck_type, no combat_condition, no
    inventory_condition, no post_combat. These are the baseline navigation
    edges a player can always follow.

    Returns: dict[paragraph_id, list of (target, label_short)]
    """
    graph: dict[int, list[tuple[int, str]]] = {}
    for k, sec in gd.items():
        try:
            paragraph = int(k)
        except ValueError:
            continue
        edges: list[tuple[int, str]] = []
        for ch in sec.get('choices', []):
            if ch.get('luck_type'):
                continue
            if ch.get('combat_condition'):
                continue
            if ch.get('inventory_condition'):
                continue
            if ch.get('post_combat'):
                continue
            # group_105 DOC-04: retired exits are not shown; spell, gold, origin and item-set gates are conditional too.
            if ch.get('retired') or ch.get('spell') or ch.get('spell_any') or ch.get('spell_gate') or ch.get('inventory_all') or ch.get('only_after_unlucky') or ch.get('purchase') or ch.get('pickup_batch'):
                continue
            if ch.get('gold_condition') is not None or ch.get('from_section') is not None:
                continue
            target = ch.get('target')
            if target is None:
                continue
            label = ch.get('label', '')
            short = label.split('(')[0].strip() or f"→ {target}"
            edges.append((int(target), short))
        graph[paragraph] = edges
    return graph


def build_full_graph(gd: dict) -> dict[int, list[tuple[int, str, dict]]]:
    """All edges including conditional ones, for fallback path search when
    basic graph fails to reach a target."""
    graph: dict[int, list[tuple[int, str, dict]]] = {}
    for k, sec in gd.items():
        try:
            paragraph = int(k)
        except ValueError:
            continue
        edges: list[tuple[int, str, dict]] = []
        for ch in sec.get('choices', []):
            if ch.get('retired'):
                continue
            target = ch.get('target')
            if target is None:
                continue
            label = ch.get('label', '')
            short = label.split('(')[0].strip() or f"→ {target}"
            cond = {k: v for k, v in ch.items() if k in (
                'luck_type', 'combat_condition', 'inventory_condition',
                'post_combat', 'spell', 'spell_any', 'spell_gate', 'gold_condition',
                'from_section', 'inventory_all', 'inventory_missing'
            )}
            edges.append((int(target), short, cond))
        r = sec.get('riddle')
        if isinstance(r, dict):
            vt = r.get('valid_targets')
            rts = []
            if isinstance(vt, list):
                rts = [t for t in vt if isinstance(t, int)]
            elif isinstance(vt, dict):
                rts = [t for t in vt.values() if isinstance(t, int)]
            for rt in rts:
                edges.append((int(rt), f"[riddle: answer §{paragraph} correctly]", {'riddle': True}))
            ft = r.get('fail_target')
            if isinstance(ft, int):
                edges.append((int(ft), f"[riddle: 3 wrong answers at §{paragraph}]", {'riddle': True}))
        graph[paragraph] = edges
    return graph


# ─────────────────────────────────────────────────────────────────────────────
# BFS
# ─────────────────────────────────────────────────────────────────────────────

def bfs(graph: dict, start: int, goal: int, must_visit: Optional[list[int]] = None) -> Optional[list[tuple[int, str]]]:
    """Find a shortest path from start to goal.

    If must_visit is given, the path is required to pass through ALL listed
    paragraphs (in any order) before reaching goal. Implemented by chaining
    BFS searches: start → must_visit[0] → must_visit[1] → … → goal.

    Returns a list of (target_paragraph, click_label) describing each click,
    or None if no path exists.
    """
    if must_visit:
        full: list[tuple[int, str]] = []
        cursor = start
        for waypoint in must_visit + [goal]:
            segment = _bfs_one(graph, cursor, waypoint)
            if segment is None:
                return None
            full.extend(segment)
            cursor = waypoint
        return full
    return _bfs_one(graph, start, goal)


GATED_KEYS = ('inventory_condition', 'inventory_all', 'spell', 'spell_any', 'spell_gate', 'gold_condition', 'from_section')


def _edge_cost(edge) -> int:
    # group_107: a way that needs an item, a spell, gold or an origin costs 10, a free way 1 (Dijkstra below)
    cond = edge[2] if len(edge) > 2 and isinstance(edge[2], dict) else {}
    return 10 if any(cond.get(k) for k in GATED_KEYS) else 1


def _bfs_one(graph: dict, start: int, goal: int) -> Optional[list[tuple[int, str]]]:
    if start == goal:
        return []
    import heapq
    best = {start: 0}
    parent: dict[int, tuple[int, str]] = {}
    heap = [(0, 0, start)]
    order = 0
    while heap:
        dist, _, node = heapq.heappop(heap)
        if dist > best.get(node, 1 << 30):
            continue
        if node == goal:
            path: list[tuple[int, str]] = []
            cur = goal
            while cur != start:
                prev, lab = parent[cur]
                path.append((cur, lab))
                cur = prev
            path.reverse()
            return path
        for edge in graph.get(node, []):
            target, label = edge[0], edge[1]
            nd = dist + _edge_cost(edge)
            if nd < best.get(target, 1 << 30):
                best[target] = nd
                parent[target] = (node, label)
                order += 1
                heapq.heappush(heap, (nd, order, target))
    return None


# ─────────────────────────────────────────────────────────────────────────────
# Smoke-test scenarios
# ─────────────────────────────────────────────────────────────────────────────

# Each scenario:
#   id: short slug for the section header
#   target: paragraph to reach
#   what_to_check: human-readable description
#   must_visit: optional list of waypoint paragraphs the path must include
#   commit: which commit introduced the change being verified

SCENARIOS = [
    # ── i18n / localization ──
    {
        "id": "i18n_ru_fallback_non_russian_lang",
        "target": 1,
        "what_to_check": "Switch the language via the picker (title screen or menu) to EN, FR or UK. All four locales are complete: paragraph prose, choice labels, the combat window (enemy cards, captions, round, spell and healing buttons), luck checks, the bag and the map are drawn in the active language; NO raw key names (latin snake_case) anywhere; document.title stays set; switching back to RU repaints the page live. Log and journal lines already written keep their language. The combat, luck and pick-up windows are modal - the menu cannot be reached while one is open, so the language is switched between them.",
        "commit": "group_72",
    },
    # ── Illustrations ────────────────────────────────────────────────────
    {
        "id": "art54_cold_open",
        "target": 1,
        "what_to_check": "Cold-open art54_forest_path renders above paragraph text on game start.",
        "commit": "a88a0c6",
    },
    {
        "id": "art01_preserved_at_§14",
        "target": 14,
        "what_to_check": "The original art01_enchanted_forest_start still renders at §14 (was preserved when §1 routing moved to art54).",
        "commit": "a88a0c6",
    },
    {
        "id": "art53_after_six_legged_beast",
        "target": 311,
        "what_to_check": "art53_six_legged_beast renders. Hero kneels by a six-legged corpse with a leather pouch containing a gold whistle and diamond.",
        "commit": "a88a0c6",
    },

    # ── Group 5 (P0): fatal-unlucky death overlay ─────────────────────────
    {
        "id": "fatal_unlucky_§203_drowning",
        "target": 203,
        "what_to_check": "On entering §203 a luck modal appears. Choose 'unlucky' (or fail the dice). Engine should route directly to the death overlay with the full §203 paragraph text and a 'Начать заново' button — NOT a blank screen.",
        "commit": "7a294e5",
    },
    {
        "id": "fatal_unlucky_§289_falling_tree",
        "target": 289,
        "what_to_check": "Same as §203: failed luck → death overlay, not blank UI.",
        "commit": "7a294e5",
    },
    {
        "id": "fatal_unlucky_§377",
        "target": 377,
        "what_to_check": "Same as §203: failed luck → death overlay, not blank UI.",
        "commit": "7a294e5",
    },

    # ── Group 3.1: §166 Green Sword conditional gating ────────────────────
    {
        "id": "sword_gate_§1003_NO_sword",
        "target": 1003,
        "what_to_check": "Without 'Целый меч' in inventory, the §1003 screen should show three buttons: 'Слабость' (spell), 'Огонь' (spell), and 'Обнажить меч и сразиться (633)'. The button 'Если у вас есть меч Зеленого рыцаря (166)' must be HIDDEN.",
        "commit": "1fd8e6a",
    },
    {
        "id": "sword_gate_§1003_WITH_sword",
        "target": 1003,
        "must_visit": [757],
        "what_to_check": "After visiting §757 (where the sword is granted via auto_items), §1003 should show all four buttons including the conditional one to §166. Click §166 to confirm it leads to §1101.",
        "commit": "1fd8e6a + cce1a1f",
    },
    {
        "id": "sword_gate_§135_NO_sword",
        "target": 135,
        "what_to_check": "Without 'Целый меч', §135 hides the §166 branch. Only the §633 (death) fallback remains.",
        "commit": "1fd8e6a",
    },
    {
        "id": "sword_gate_§135_WITH_sword",
        "target": 135,
        "must_visit": [757],
        "what_to_check": "With 'Целый меч' in inventory, §135 shows the §166 branch in addition to the §633 fallback.",
        "commit": "1fd8e6a",
    },

    # ── Group 3.2: §1085 Gold Key conditional door ────────────────────────
    {
        "id": "gold_key_§1085_NO_key",
        "target": 1085,
        "what_to_check": "Without 'Золотой ключ' in inventory, §1085 shows ONLY the fallback 'Идти в другую дверь (459)'. The success branch 'Открыть дверь Золотым ключом (1115)' is hidden.",
        "commit": "9b2f60b",
    },
    {
        "id": "gold_key_§1085_WITH_key_via_§440",
        "target": 1085,
        "must_visit": [440],
        "what_to_check": "Win the dragon fight at §440: the 'Золотой ключ' is offered after the victory (post_combat_items, never on entry). Take it; §1085 then shows BOTH buttons. Choose the gold-key option to confirm it leads to §1115.",
        "commit": "9b2f60b",
    },
    {
        "id": "gold_key_sec1085_WITH_key_via_sec1172",
        "target": 1085,
        "must_visit": [1172],
        "what_to_check": "Alternate acquisition path: sec.1172 grants 'Zolotoj kljuch' via auto_items after the dragon-route victory (different graph subtree from sec.440). After visiting sec.1172, sec.1085 should show BOTH the gold-key button (target 1115) and the fallback (target 459). Click the gold-key option to confirm canonical sec.1115 routing. Catches a regression in which sec.1172 grant breaks while sec.440 still works.",
        "commit": "group_6_gold_key (verification)",
    },

    # ── Group 6: Vodyanoy paradox ─────────────────────────────────────────
    {
        "id": "vodyanoy_paradox_§642",
        "target": 642,
        "must_visit": [873, 767],
        "what_to_check": "Carry several items + 10+ gold into §873. Drink water (→§767, costs 2g). Wake at §642: notification should show '− весь инвентарь (N)' AND '− N золотых'. Open inventory: empty. HUD gold counter: 0. Then continue to §438.",
        "commit": "8a2b448",
    },

    # ── Group 1.4 + extension: White Arrow chain ─────────────────────────
    {
        "id": "white_arrow_acq_§688",
        "target": 688,
        "what_to_check": "On entering §688 the hero finds a white-fletched arrow in the throne's secret compartment: the pick-up dialog offers 'Белая стрела' (take it with «+ Взять»), and the knowledge 'Знание о троне' is learned silently - it shows in the bag without a drop button (group_85 AS-12).",
        "commit": "87a58d2",
    },
    {
        "id": "white_arrow_offer_§535_NO_arrow",
        "target": 535,
        "what_to_check": "Without any of the four items in inventory, §535 should ONLY show 'Если у вас ничего нет (354)'. The three offer buttons (Белая стрела, Бриллиант, Золотой свисток) must be hidden.",
        "commit": "87a58d2",
    },
    {
        "id": "white_arrow_offer_§535_WITH_arrow",
        "target": 535,
        "must_visit": [688],
        "what_to_check": "After §688 (white arrow grant), §535 shows the 'Белую стрелу (2)' offer button.",
        "commit": "87a58d2",
        "state_route": "1) Hash-load #688 (append to the URL, press F5): the pick-up dialog offers 'Белая стрела' - take it, «Готово»; the game autosaves.\n2) Hash-load #535.\n3) Verify the 'Белую стрелу (2)' offer button as described above.",
    },
    {
        "id": "white_arrow_door_§1196",
        "target": 1196,
        "must_visit": [688],
        "what_to_check": "With white arrow in inventory, §1196 shows 'Открыть дверь с белой стрелой (871)' option. Without it, only the unconditional alternatives are visible.",
        "commit": "87a58d2",
    },

    # ── Group 8: §570 black arrows ────────────────────────────────────────
    {
        "id": "black_arrows_§570",
        "target": 570,
        "what_to_check": "On entering §570, auto_items grants 'Здесь 5 чёрных стрел' as a single inventory entry. Open inventory after entering to confirm.",
        "commit": "41a7e6a",
    },

    # ── Group 1.4: missing item acquisitions ─────────────────────────────
    {
        "id": "sword_acq_§757",
        "target": 757,
        "what_to_check": "On entering §757 the pick-up dialog offers 'Целый меч'. There is no separate +1 SKILL notification any more (group_107 C1-043): the sword's +1 is its own equipment effect, applied in combat (G-09), so the HUD SKILL does not change on pick-up.",
        "commit": "cce1a1f",
    },
    {
        "id": "gold_key_acq_§1172",
        "target": 1172,
        "what_to_check": "§1172 (the second dragon head): before «Вступить в бой» nothing is offered; after the victory the 'Золотой ключ' is offered (post_combat_items). The bag shows it after taking.",
        "commit": "cce1a1f",
    },

    # ── Group 12 (partial): Bronze whistle gates ──────────────────────────
    {
        "id": "bronze_whistle_§810_offer",
        "target": 810,
        "what_to_check": "Without 'Бронзовый свисток' in inventory, §810 hides the 'Бронзовый свисток (395)' branch. With it, button is visible.",
        "commit": "7e00452",
    },

    # ── Group 16: gold_condition gating + gold_cost deduction ──────────
    {
        "id": "gold_gate_§774_NO_gold",
        "target": 774,
        "what_to_check": "With 0 gold, §774 hides both 'Если есть 1 золотой (686)' and 'Если есть 5 золотых (299)' buttons. Remaining choices: §1132 (wood-piece fallback), §251 (figurine key, gated), §1084 (silver vessel), §848 (glass vessel), §1003 (exit).",
        "commit": "group_16",
    },
    {
        "id": "gold_gate_§774_WITH_1g_only",
        "target": 774,
        "what_to_check": "With 1–4 gold, the 1-gold button is visible but the 5-gold button stays hidden. Click 1-gold button — §686 deducts 1 gold via auto_items.",
        "commit": "group_16",
    },
    {
        "id": "gold_gate_§774_WITH_5g",
        "target": 774,
        "what_to_check": "With 5+ gold, both gold buttons visible. Click 5-gold button — 5 gold deducted via gold_cost, navigation to §299. After arriving at §299 (hatch opens), gold balance shows the 5g deduction.",
        "commit": "group_16",
    },
    {
        "id": "gold_gate_§686_to_§299_4g_more",
        "target": 686,
        "what_to_check": "After entering §686 via the 1-gold branch (already lost 1g), the 'Сделаете это — кинуть ещё 4 золотых (299)' button is hidden if gold<4, visible otherwise. Click it: 4 gold deducted, navigate to §299.",
        "commit": "group_16",
    },
    {
        "id": "figurine_key_gate_§774_NO_key",
        "target": 774,
        "what_to_check": "Without 'Фигурный ключ' in inventory, §774 hides ch[1] 'Если фигурный ключ (251)'. With it (via §340 shop purchase 2g), button visible. This is the second usage of the key after §1208 from commit ab5e585.",
        "commit": "group_16",
    },
    {
        "id": "wood_piece_gate_§774_NO_wood",
        "target": 774,
        "what_to_check": "Without 'Красивый кусочек дерева' in inventory, §774 hides ch[0] 'Если есть красивый кусочек дерева — попробовать им (1132)'. With it (via §340 shop purchase 1g), button visible. After click → §1132 narrates that the wood piece does not fit and routes back to §774, so it's a deliberate dead-end option in the canon.",
        "commit": "group_18",
    },

    # ── Conditional gating regressions (user smoke-test 2026-05-11) ──────
    {
        "id": "rope_gate_§412_NO_rope",
        "target": 412,
        "what_to_check": "Without 'Верёвка' in inventory, §412 hides the 'Если есть верёвка — взобраться на скалу (375)' button. Remaining choices: обойти скалу (214), вернуться на развилку (424), и Левитация (405) — последняя disabled если 0 заклятий.",
        "commit": "user_smoke_test_2026_05_11",
    },
    {
        "id": "rope_gate_§412_WITH_rope",
        "target": 412,
        "must_visit": [1193],
        "what_to_check": "After visiting §1193 (which grants 'Верёвка'), §412 shows the rope-climb button. Click to verify navigation to §375.",
        "commit": "user_smoke_test_2026_05_11",
    },
    {
        "id": "rope_gate_§464_NO_rope",
        "target": 464,
        "what_to_check": "Without 'Верёвка' in inventory, §464 hides the 'Если есть веревка (530)' button.",
        "commit": "user_smoke_test_2026_05_11",
    },
    {
        "id": "gold_whistle_gate_§725_NO_whistle",
        "target": 725,
        "what_to_check": "Without 'Золотой свисток' in inventory, §725 hides the 'если есть Золотой свисток (142)' button.",
        "commit": "user_smoke_test_2026_05_11",
    },

    # ── Group 14: shop / buy-choice engine ──────────────────────────
    {
        "id": "shop_§340_food_purchase",
        "target": 340,
        "what_to_check": "On entering §340 the peasant shop renders 12 purchase buttons (pineapple, banana and lemon - each to eat now or to take along - plus 6 goods) above 3 navigation buttons. Each purchase shows a gold-coin icon and a cost. Click 'Купить ананас' — 2 gold deducted, stamina +3. Goods turn into '✓ …' after one purchase.",
        "commit": "group_14",
    },
    {
        "id": "shop_§340_item_purchase_bracelet",
        "target": 340,
        "what_to_check": "Click 'Купить серебряный браслет' — 4 gold deducted, 'Серебряный браслет' added to inventory, button greys out with '✓ Купить...' label so it can't be re-bought.",
        "commit": "group_14",
    },
    {
        "id": "shop_§340_disabled_when_broke",
        "target": 340,
        "what_to_check": "With low gold (e.g. 2g remaining), expensive items (золотая устрица 8g, попона 5g, браслет 4g) render greyed out with tooltip 'Не хватает золота (2/N)'. Affordable items remain active.",
        "commit": "group_14",
    },

    # ── Group 11 + group 17: unblocked consumers ─────────────────────────
    {
        "id": "bracelet_gate_§1090_WITH_bracelet",
        "target": 1090,
        "must_visit": [340],
        "what_to_check": "After buying 'Серебряный браслет' at §340, §1090 ch[1] 'Подарить серебряный браслет (874)' becomes visible. Without it, button is hidden (this branch was unreachable until shop landed).",
        "commit": "group_14 (unblocks group_11)",
    },
    {
        "id": "figurine_key_gate_§1208_WITH_key",
        "target": 1208,
        "must_visit": [340],
        "what_to_check": "After buying 'Фигурный ключ' at §340, §1208 ch[0] 'Если у вас есть фигурный ключ — открыть средний сундук (984)' becomes visible.",
        "commit": "group_14 (unblocks group_17)",
    },

    # ── Group 15: post-combat item grants via `acquires` field ────────────
    {
        "id": "acquires_§58_whistle_after_goblin",
        "target": 58,
        "what_to_check": "On entering §58 a single Goblin combat starts. After winning, click 'Взять бронзовый свисток...'. The choice should grant 'Бронзовый свисток' via the new acquires field (deposited into inventory before navigation to §580). Open inventory after to confirm.",
        "commit": "group_15",
    },
    {
        "id": "acquires_§69_whistle_and_key_after_two_goblins",
        "target": 69,
        "what_to_check": "On entering §69 two-Goblin combat starts. After winning, the (relabelled) 'Забрать бронзовый свисток и медный ключик...' choice grants BOTH items via acquires array. Inventory should gain 2 entries.",
        "commit": "group_15",
    },
    {
        "id": "acquires_§233_whistle_and_key_post_combat_added",
        "target": 233,
        "what_to_check": "§233 had a descriptive label about taking whistle + key but no post_combat flag before this commit. Now the choice appears only after combat resolution and grants both items.",
        "commit": "group_15",
    },
    {
        "id": "acquires_§250_whistle_after_two_goblins",
        "target": 250,
        "what_to_check": "On entering §250 two-Goblin combat starts. After winning, the 'Взять бронзовый свисток и идти по дороге вдоль реки' choice grants 'Бронзовый свисток'.",
        "commit": "group_15",
    },
    {
        "id": "acquires_§567_whistle_and_key_post_combat_added",
        "target": 567,
        "what_to_check": "§567 had no post_combat flag before this commit. Now after winning the two-Goblin fight, the choice grants both whistle and key.",
        "commit": "group_15",
    },
    {
        "id": "acquires_§717_whistle_after_two_goblins",
        "target": 717,
        "what_to_check": "On entering §717 two-Goblin combat starts. After winning, 'Взять бронзовый свисток и идти дальше в лес' grants 'Бронзовый свисток'.",
        "commit": "group_15",
    },
    # ── Group 6: fish_help (item 1 of 13) — paragraph-arithmetic via inventory_condition ─
    {
        "id": "fish_help_acq_sec13",
        "target": 13,
        "what_to_check": "On entering sec.13 the only choice 'Теперь обратите внимание на местность (639)' grants the knowledge 'Помощь рыбки' (acquires). Knowledge is learned silently - no notification - and shows in the bag without a drop button. Note: sec.195 (put fish in bag) is the alternative acquisition path and must NOT grant the help token.",
        "commit": "group_6_fish_help",
    },
    {
        "id": "fish_help_sec32_NO_token",
        "target": 32,
        "what_to_check": "Without 'Помощь рыбки' in inventory, entering sec.32 should trigger the death overlay (canonical drowning). The filtered-choices dead-end fix routes raw-1 / visible-0 paragraphs to showDeathOverlay correctly.",
        "commit": "group_6_fish_help",
    },
    {
        "id": "fish_help_sec32_WITH_token",
        "target": 32,
        "must_visit": [13],
        "what_to_check": "After visiting sec.13 (where 'Помощь рыбки' is granted on click of the navigation choice), sec.32 should show one button: 'Позвать на помощь Золотую рыбку (47)'. Click → sec.47 → sec.717 rescue.",
        "commit": "group_6_fish_help",
        "state_route": "1) Hash-load #13 and click the only nav choice 'Теперь обратите внимание на местность (639)': 'Помощь рыбки' is granted on that click (acquires field), and the game autosaves.\n2) Hash-load #32.\n3) Verify the single fish button (47) as described above.",
    },
    {
        "id": "fish_help_sec203_NO_token",
        "target": 203,
        "what_to_check": "Without 'Помощь рыбки', sec.203 should show only the luck-roll button (existing fatal_unlucky route preserved). Failed luck → death overlay.",
        "commit": "group_6_fish_help",
    },
    {
        "id": "fish_help_sec203_WITH_token",
        "target": 203,
        "must_visit": [13],
        "what_to_check": "With 'Помощь рыбки', sec.203 should show TWO buttons: 'Проверить удачу' AND 'Позвать на помощь Золотую рыбку (218)'. Player can bypass the luck check entirely. Click the fish button → sec.218 → sec.62.",
        "commit": "group_6_fish_help",
        "state_route": "1) Hash-load #13 and click the only nav choice to sec.639: 'Помощь рыбки' granted on click.\n2) Hash-load #203.\n3) Verify BOTH buttons (luck roll + fish 218) as described above.",
    },
    {
        "id": "fish_help_sec699_WITH_token",
        "target": 699,
        "must_visit": [13],
        "what_to_check": "With 'Помощь рыбки', sec.699 (carnivorous fish lake) should show 'Позвать на помощь Золотую рыбку (714)'. Click → sec.714 → sec.58.",
        "commit": "group_6_fish_help",
        "state_route": "1) Hash-load #13 and click the only nav choice to sec.639: 'Помощь рыбки' granted on click.\n2) Hash-load #699.\n3) Verify the fish button (714) as described above.",
    },
    # ── Group 6: candle_lamp (item 3 of 13) — +10 light-source mechanic ─
    {
        "id": "candle_lamp_acq_sec929",
        "target": 929,
        "what_to_check": "On entering sec.929 (the buried chest) +10 gold and +1 LUCK apply, and 'Свеча' and 'Серебряное кольцо' are offered in the pick-up dialog. Leaving to sec.167 without taking them does not grant them later.",
        "commit": "group_6_candle_lamp",
    },
    {
        "id": "candle_lamp_sec696_NO_token",
        "target": 696,
        "what_to_check": "Without 'Свеча' in inventory, sec.696 (tunnel-of-darkness hatch) should show ONLY the two darkness-fallback buttons (right wall sec.1091 / left wall sec.909). The +10 light-source success button 'Зажечь свечу или светильник (706)' must be hidden.",
        "commit": "group_6_candle_lamp",
    },
    {
        "id": "candle_lamp_sec696_WITH_token",
        "target": 696,
        "must_visit": [600],
        "what_to_check": "After sec.600 (the tavern chest offers 'Огниво', 'Незажжённая свеча' and 'Белая стрела' - take the candle and the flint), sec.696 shows 'Зажечь свечу или светильник (706)' alongside the two darkness branches: the tavern candle lights only with the flint (group_107 C1-035). Click it → sec.706. With the unlit candle but no flint the light branch stays hidden; a lit 'Свеча' (sec.929) opens it alone.",
        "commit": "group_6_candle_lamp",
    },
    {
        "id": "candle_lamp_sec1000_NO_token",
        "target": 1000,
        "what_to_check": "Without 'Свеча' in inventory, sec.1000 (post-Goblins darkness) shows ONLY the two darkness fallbacks (right wall sec.924 / left wall sec.726). Light button hidden.",
        "commit": "group_6_candle_lamp",
    },
    {
        "id": "candle_lamp_sec1000_WITH_token",
        "target": 1000,
        "must_visit": [600],
        "what_to_check": "With 'Незажжённая свеча' and 'Огниво' from sec.600 (or a lit 'Свеча' from sec.929), sec.1000 shows 'Зажечь свечу или светильник (1010)' alongside the two darkness fallbacks. Click → sec.1010.",
        "commit": "group_6_candle_lamp",
    },
    # ── Group 6: figured_key (item 4 of 13) — shop-purchase gating regression fix ─
    {
        "id": "figured_key_sec804_NO_key",
        "target": 804,
        "what_to_check": "With an empty bag sec.804 (locked hatch, item-offer prompt) shows only the exit (590): each special exit checks its own item - медный ключик (1064), кусок металла (1184), фигурный ключ (895).",
        "commit": "group_6_figured_key",
    },
    {
        "id": "figured_key_sec804_WITH_key",
        "target": 804,
        "must_visit": [340],
        "what_to_check": "After buying 'Фигурный ключ' at sec.340 (2 gold), sec.804 shows 'Фигурный ключ (895)' next to the exit (590); the other two special exits need their own items. Click it: routes to sec.895 size-fail narrative, then sec.590 exit.",
        "commit": "group_6_figured_key",
    },
    # ── Group 6: castle_key (item 5 of 13) — +40 consumer doors via inventory_condition ─
    {
        "id": "castle_key_acq_sec471",
        "target": 471,
        "what_to_check": "sec.471 grants 'Ключ Чёрного замка' (plus 8 gold and 'Медный браслет') via existing auto_items on entry — this acquisition was shipped earlier and is the upstream for all four consumer-door scenarios below. Open inventory after entering: 'Ключ Чёрного замка' present.",
        "commit": "group_6_castle_key (acquisition reused)",
    },
    {
        "id": "castle_key_sec91_NO_key",
        "target": 91,
        "what_to_check": "Without any +40 key (Ключ Чёрного замка, a signet, Ключ медведя, Ключ «Всё») sec.91 shows ONLY the corridor fallback (671); 'Отпереть дверь ключом (131)' is hidden (group_107 C1-036: the +40 family).",
        "commit": "group_6_castle_key",
    },
    {
        "id": "castle_key_sec91_WITH_key",
        "target": 91,
        "must_visit": [471],
        "what_to_check": "After sec.471 (take 'Ключ Чёрного замка' in the pick-up dialog), sec.91 shows 'Отпереть дверь ключом (131)' and the fallback (671). Click the key → sec.131 ('Вы достаете ключ. Он легко поворачивается'). Any +40 key works here (a signet, Ключ медведя, Ключ «Всё»).",
        "commit": "group_6_castle_key",
    },
    {
        "id": "castle_key_sec687_WITH_key",
        "target": 687,
        "must_visit": [471],
        "what_to_check": "With a +40 key, sec.687 shows 'Отпереть дверь ключом (727)' alongside the fallback (1009). Click the key → sec.727 stairwell narrative.",
        "commit": "group_6_castle_key",
    },
    {
        "id": "castle_key_sec694_WITH_key",
        "target": 694,
        "must_visit": [471],
        "what_to_check": "With a +40 key, sec.694 shows 'Отпереть дверь ключом (734)' alongside the fallback (1046). Click the key → sec.734 'Достав ключ, вы отпираете дверь' → sec.671.",
        "commit": "group_6_castle_key",
    },
    {
        "id": "castle_key_sec768_WITH_key",
        "target": 768,
        "must_visit": [471],
        "what_to_check": "With a +40 key, sec.768 shows 'Отпереть дверь ключом (808)' alongside the fallback (362). Click the key → sec.808 → sec.1150.",
        "commit": "group_6_castle_key",
    },
    # ── Group 6: bear_key (item 6 of 13) — +40 castle doors, "Медный ключик" unified ─
    {
        "id": "bear_key_acq_sec612",
        "target": 612,
        "what_to_check": "sec.612 (the bear's gift after rescuing the cub) offers 'Ключ медведя' - a +40 key («им можно открыть многие двери в замке», group_107 C1-036) - and the magic bell. Take them and continue to sec.1106.",
        "commit": "group_6_bear_key",
    },
    {
        "id": "bear_key_sec803_NO_key",
        "target": 803,
        "what_to_check": "Without the goblins' 'Медный ключик' (taken after the goblin fights at §69 / §233 / §567) sec.803 shows ONLY the window (323) and the back door (607). The bear's key of §612 does not open this lock.",
        "commit": "group_6_bear_key",
    },
    {
        "id": "bear_key_sec803_WITH_key",
        "target": 803,
        "must_visit": [69],
        "what_to_check": "Win the two-goblin fight at §69 and take the bronze whistle and 'Медный ключик' («Забрать… (19)»); sec.803 then shows 'Есть медный ключик, то достаньте его и (1035)'. Click it → the storeroom (sec.1035). The bear's key of §612 does NOT open this lock.",
        "commit": "group_6_bear_key",
    },
    {
        "id": "bear_key_sec804_NO_key",
        "target": 804,
        "what_to_check": "Without 'Медный ключик' sec.804 hides 'Может быть, есть медный ключик (1064)'. The other special exits check their own items, so with an empty bag only the exit (590) remains.",
        "commit": "group_6_bear_key",
    },
    {
        "id": "bear_key_sec851_WITH_key",
        "target": 851,
        "must_visit": [612],
        "what_to_check": "After sec.612 ('Ключ медведя'), sec.851 shows 'Отпереть дверь ключом (891)' alongside the fallback (881). A metal +40 key turns this lock and snaps in it (consumed); a signet does not open it (group_107 C1-036).",
        "commit": "group_6_bear_key",
        "state_route": "1) Hash-load #612: the pick-up dialog offers 'Ключ медведя' - take it, «Готово» (autosave).\n2) Hash-load #851.\n3) Verify the key option (891) alongside the fallback (881) as described above.",
    },
    {
        "id": "bear_key_sec881_WITH_key",
        "target": 881,
        "must_visit": [612],
        "what_to_check": "After sec.612, sec.881 shows 'Отпереть дверь ключом (921)' alongside the fallback (1123). Click → sec.921 (the tomb entrance).",
        "commit": "group_6_bear_key",
        "state_route": "1) Hash-load #612: take 'Ключ медведя' in the pick-up dialog.\n2) Hash-load #881.\n3) Verify the key option (921) alongside the fallback (1123) as described above.",
    },
    # ── Group 6: thread_ball (item 8 of 13) — Klubochek crossroads +50 mechanic ─
    {
        "id": "thread_ball_acq_sec198",
        "target": 198,
        "what_to_check": "sec.198 (Лесовичок encounter) should now grant 'Клубочек' on click of the only nav choice to sec.54. Open inventory after entering sec.54: 'Клубочек' present. The narrative explicitly establishes the +50-crossroads mechanic in the paragraph text.",
        "commit": "group_6_thread_ball",
    },
    {
        "id": "thread_ball_sec108_NO_klubochek",
        "target": 108,
        "what_to_check": "Without 'Клубочек' in inventory, sec.108 (first forest crossroads) shows TWO manual-direction buttons: sec.485 (направо) and sec.64 (налево). The klubochek-follow button must be HIDDEN.",
        "commit": "group_6_thread_ball",
    },
    {
        "id": "thread_ball_sec108_WITH_klubochek",
        "target": 108,
        "must_visit": [198],
        "what_to_check": "After sec.198, sec.108 shows 'Идти за клубочком (158)' and the two manual directions. Taking a manual direction (485 / 64) loses the ball («клубочек укатится», group_107 C1-025); following it to sec.158 and on to sec.747 spends it («клубка за ними нет»).",
        "commit": "group_6_thread_ball",
    },
    {
        "id": "thread_ball_sec366_WITH_klubochek",
        "target": 366,
        "must_visit": [198],
        "what_to_check": "After sec.198, sec.366 shows 'Идти за клубочком (416)' and the three manual choices; turning left (483) or right (473) loses the ball, straight on (549) keeps it. Following it → sec.416 → back to sec.366.",
        "commit": "group_6_thread_ball",
    },
    {
        "id": "thread_ball_sec401_WITH_klubochek",
        "target": 401,
        "must_visit": [198],
        "what_to_check": "After sec.198, sec.401 shows 'Идти за клубочком (451)' and the two manual choices; turning to it (381) loses the ball. Following it → sec.451 → back to sec.401.",
        "commit": "group_6_thread_ball",
    },
    # ── Group 6: ruby_ring (item 9 of 13) — canonical Princess wake-up via +401 ─
    {
        "id": "ruby_ring_acq_sec1071",
        "target": 1071,
        "what_to_check": "sec.1071: the hero puts on 'Перстень с рубином' - it is equipped (weightless, no pick-up dialog, it cannot be lost to a full bag, group_107 C1-056) and shows in the bag. The four cabinet inspections (797 / 411 / 850 / 297) remain.",
        "commit": "group_6_ruby_ring",
    },
    {
        "id": "ruby_ring_sec226_NO_ring",
        "target": 226,
        "what_to_check": "Without 'Перстень с рубином' in inventory, sec.226 (Princess bed) shows ONLY the two no-progress fallbacks (sec.1057 mirror / sec.860 candle-tables). The new gated 'Использовать Перстень с рубином (627)' button must be HIDDEN. This is the canonical fail-state where the Princess cannot be woken.",
        "commit": "group_6_ruby_ring",
    },
    {
        "id": "ruby_ring_sec226_WITH_ring",
        "target": 226,
        "must_visit": [1071],
        "what_to_check": "After visiting sec.1071, sec.226 should show THREE buttons including the new gated 'Использовать Перстень с рубином (627)'. Click it → sec.627 canonical Princess wake-up narrative ('свет свечи падает на рубин перстня, и камень оживает'). sec.627 then routes to sec.1120 (Barlad alive) or sec.1220 (Barlad dead, victory). This is the canonical centerpiece of the game victory route, previously unreachable.",
        "commit": "group_6_ruby_ring",
    },
    # ── Group 6: ruby_star (item 10 of 13) — +71 path-hint mechanic ─
    {
        "id": "ruby_star_acq_sec791",
        "target": 791,
        "what_to_check": "sec.791 (small chest in upper room) should now grant 'Рубиновая звезда' via auto_items on entry. Open inventory after entering sec.791: 'Рубиновая звезда' present. Four exit choices (sec.1029 / sec.836 / sec.907 / sec.1075) remain unchanged.",
        "commit": "group_6_ruby_star",
    },
    {
        "id": "ruby_star_sec637_WITH_star",
        "target": 637,
        "must_visit": [791],
        "what_to_check": "After visiting sec.791, sec.637 (corridor fork sec.1105 right / sec.676 left) should show THREE buttons including the new gated 'Прочитать подсказку Рубиновой звезды (708)'. Click the star button → sec.708 'У правого прохода звезда сияет ярче, чем у левого'.",
        "commit": "group_6_ruby_star",
        "state_route": "1) Hash-load #791: the pick-up dialog offers 'Рубиновая звезда' - take it.\n2) Hash-load #637.\n3) Verify the star-hint button (708) as described above.",
    },
    {
        "id": "ruby_star_sec846_WITH_star",
        "target": 846,
        "must_visit": [791],
        "what_to_check": "After visiting sec.791, sec.846 (low corridor with left side-passage) shows THREE buttons including gated 'Прочитать подсказку Рубиновой звезды (917)'. Click → sec.917 hint pointing to side-passage (sec.296).",
        "commit": "group_6_ruby_star",
    },
    {
        "id": "ruby_star_sec934_WITH_star",
        "target": 934,
        "must_visit": [791],
        "what_to_check": "After visiting sec.791, sec.934 (three-way intersection) shows FOUR buttons including the new gated star option leading to sec.1005 hint about left corridor (sec.1001).",
        "commit": "group_6_ruby_star",
    },
    {
        "id": "ruby_star_sec1082_WITH_star",
        "target": 1082,
        "must_visit": [791],
        "what_to_check": "After visiting sec.791, sec.1082 (post-Orcs room with three doors) shows FOUR buttons including the gated star option to sec.1153 hint about the right door (sec.136).",
        "commit": "group_6_ruby_star",
    },
    # ── Group 6: spell_book (item 11 of 13) — +24 inscription-decoder mechanic ─
    {
        "id": "spell_book_acq_sec1137",
        "target": 1137,
        "what_to_check": "sec.1137 (post-РУКА monster Hand-loot discovery) should now grant 'Книга' via auto_items on entry. Open inventory after entering sec.1137: 'Книга' present. The only exit choice (sec.397) remains unchanged.",
        "commit": "group_6_spell_book",
    },
    {
        "id": "spell_book_sec4_WITH_book",
        "target": 4,
        "must_visit": [1137],
        "what_to_check": "After visiting sec.1137, sec.4 (stone with mystery inscriptions on forest road) should show TWO buttons including new gated 'Расшифровать с помощью Книги (28)'. Click → sec.28 with 3-answer hint (pautina/kladbishche/smert) for later item-offer puzzles.",
        "commit": "group_6_spell_book",
    },
    {
        "id": "spell_book_sec339_WITH_book",
        "target": 339,
        "must_visit": [1137],
        "what_to_check": "After visiting sec.1137, sec.339 (another stone with mystery inscriptions) shows gated 'Расшифровать с помощью Книги (363)'. Click → sec.363 fork-prophecy translation.",
        "commit": "group_6_spell_book",
    },
    {
        "id": "spell_book_sec732_WITH_book",
        "target": 732,
        "must_visit": [1137],
        "what_to_check": "After visiting sec.1137, sec.732 (7-cranes room) shows the gated 'Расшифровать надписи с помощью Книги (756)' button alongside the 7 crane-choice buttons. Click decoder → sec.756 reveals which crane is poison vs water vs medicine. Then return to sec.732 for actual crane choice.",
        "commit": "group_6_spell_book",
    },
    {
        "id": "spell_book_sec798_WITH_book",
        "target": 798,
        "must_visit": [1137],
        "what_to_check": "After visiting sec.1137, sec.798 (control panel) shows the gated 'Расшифровать надписи с помощью Книги (822)' button. Click → sec.822 reveals what each panel button corresponds to (Barlad Dert, Harem, Baron, etc).",
        "commit": "group_6_spell_book",
    },
    # ── Group 6: golden_orange (item 12 of 13) — alternative Princess wake-up via +750 ─
    {
        "id": "golden_orange_acq_sec74",
        "target": 74,
        "what_to_check": "sec.74 (fruit-island pluck of golden orange) already grants 'Золотой апельсин' + 1 LUCK via existing auto_items. Open inventory after entering sec.74: 'Золотой апельсин' present. Single exit choice (sec.614) unchanged. This is the acquisition prerequisite for the new sec.226→sec.976 wake-up route.",
        "commit": "group_6_golden_orange (acquisition reused)",
    },
    {
        "id": "golden_orange_sec226_WITH_orange_only",
        "target": 226,
        "must_visit": [74],
        "what_to_check": "After visiting sec.74 (orange acquisition) but NOT sec.1071 (ruby ring), sec.226 should show THREE buttons: gated 'Разрезать Золотой апельсин (976)' AND two fallbacks (sec.1057 mirror / sec.860 candle-tables). Click orange → sec.976 'Вы достаете золотой апельсин и разрезаете его' canonical Princess wake-up.",
        "commit": "group_6_golden_orange",
    },
    {
        "id": "golden_orange_sec226_WITH_both_ring_and_orange",
        "target": 226,
        "must_visit": [74, 1071],
        "what_to_check": "After visiting both sec.74 AND sec.1071, sec.226 shows FOUR buttons: gated ruby_ring → sec.627, gated golden_orange → sec.976, plus two fallbacks. Both wake-up routes available simultaneously; canonical alternatives. Either leads to sec.1120 (Barlad alive) or sec.1220 (victory).",
        "commit": "group_6_golden_orange",
    },
    # ── Group 6: white_arrow_navigation (item 13 of 13, FINAL) — throne-tray knowledge +400 ─
    {
        "id": "throne_knowledge_acq_sec688",
        "target": 688,
        "what_to_check": "sec.688: the pick-up dialog offers 'Белая стрела' (a physical item - take it), and the knowledge 'Знание о троне' is learned silently (no dialog; it shows in the bag without a drop button). The arrow and the knowledge are separate: the knowledge alone opens sec.741 → 1141.",
        "commit": "group_6_white_arrow_navigation (FINAL group_6 item)",
    },
    {
        "id": "throne_knowledge_sec741_NO_knowledge",
        "target": 741,
        "what_to_check": "Without 'Знание о троне' in inventory (player did NOT visit sec.688), sec.741 (Hall-of-Council throne) shows ONLY the two existing manual-door choices (sec.809 / sec.1076). The throne-knowledge gated button must be HIDDEN. Crucially: a player who acquired 'Белая стрела' at sec.600 (Vodyanoi taverna) but NOT at sec.688 should ALSO see only the two manual doors — the new token correctly distinguishes throne-knowledge from arrow possession.",
        "commit": "group_6_white_arrow_navigation",
    },
    {
        "id": "throne_knowledge_sec741_WITH_knowledge",
        "target": 741,
        "must_visit": [688],
        "what_to_check": "After visiting sec.688, sec.741 shows THREE buttons including the gated 'Применить знание о троне (1141)'. Click → sec.1141 ('Вы помните, как открывался потайной ящичек в троне…'). sec.1141 is a luck check (lucky → sec.974, unlucky → sec.1118) with the canon refusal 'Не проверять удачу' → sec.1118 without a roll and without spending Luck.",
        "commit": "group_6_white_arrow_navigation",
    },
    # ── Post-audit (Gemini 3.1 Pro): consume_on_use verification ─
    {
        "id": "consume_on_use_sec891_breaks_key",
        "target": 851,
        "must_visit": [612],
        "what_to_check": "After sec.612 (take 'Ключ медведя'), enter sec.851 and click 'Отпереть дверь ключом (891)'. Two state changes: (1) navigation to sec.891; (2) the key is gone from the bag (consume_on_use: any metal +40 key - «придется вычеркнуть ключ»), with the notification '− Ключ медведя'.",
        "commit": "group_6_post_audit_consume_on_use",
        "state_route": "1) Hash-load #612: take 'Ключ медведя' in the pick-up dialog.\n2) Hash-load #851 and click 'Отпереть дверь ключом (891)'.\n3) Verify the navigation to sec.891 AND that 'Ключ медведя' disappeared from the bag.",
    },
    {
        "id": "consume_on_use_sec976_cuts_orange",
        "target": 226,
        "must_visit": [74],
        "what_to_check": "After visiting sec.74 (orange acquisition), enter sec.226 and click the gated 'Разрезать Золотой апельсин (976)' button. Two state changes expected: (1) navigation to sec.976 Princess wake-up; (2) 'Золотой апельсин' REMOVED from S.inventory via consume_on_use. Verify inventory after the click — the orange should be gone (the ruby ring, if present, stays). Notification '− Золотой апельсин' should appear.",
        "commit": "group_6_post_audit_consume_on_use",
    },
    # ── Group 6 extension: emerald_ring (item 14, -140 fail-feedback) ─
    {
        "id": "emerald_ring_acq_sec479",
        "target": 479,
        "what_to_check": "sec.479: the hero puts on 'Перстень с изумрудом' - equipped, weightless, no pick-up dialog (group_107 C1-056); it shows in the bag. The four cabinet inspections remain.",
        "commit": "group_6_emerald_ring",
    },
    {
        "id": "emerald_ring_sec226_WITH_emerald_only",
        "target": 226,
        "must_visit": [479],
        "what_to_check": "After visiting sec.479 (emerald acquisition) but NOT sec.74 (orange) or sec.1071 (ruby), sec.226 should show THREE buttons: gated 'Попробовать Перстень с изумрудом (86)' AND two fallbacks (sec.1057 / sec.860). Click emerald → sec.86 canonical fail-feedback 'сейчас бесполезен' then sec.1034.",
        "commit": "group_6_emerald_ring",
    },
    {
        "id": "emerald_ring_sec226_WITH_all_three_items",
        "target": 226,
        "must_visit": [479, 74, 1071],
        "what_to_check": "After visiting all three ring/orange acquisition paragraphs, sec.226 shows FIVE buttons: gated ruby_ring → sec.627, gated golden_orange → sec.976, gated emerald → sec.86 (fail-feedback), plus two fallbacks. The player has full diagnostic feedback for any item choice. Canonical victory route via ruby or orange remains the success path.",
        "commit": "group_6_emerald_ring",
        "state_route": "1) Hash-load #479 ('Перстень с изумрудом' is put on), then #74 (take 'Золотой апельсин' in the pick-up dialog), then #1071 ('Перстень с рубином' is put on) - each hop autosaves.\n2) Hash-load #226.\n3) Verify FIVE buttons as described above.",
    },
    # ── Group 6 extension: bandit_tip (item 15, +910 treasure-tip) ─
    {
        "id": "bandit_tip_acq_sec385",
        "target": 385,
        "what_to_check": "sec.385 (player chose to help dying bandit with water) — clicking the only nav choice to sec.554 should grant 'Знание о кладе' via the acquires field. Open inventory after: token present. The narrative establishes the dying bandit\'s treasure tip about a dry tree with a hollow.",
        "commit": "group_6_bandit_tip",
    },
    {
        "id": "bandit_tip_sec19_NO_knowledge",
        "target": 19,
        "what_to_check": "Without 'Знание о кладе' in inventory, sec.19 (uprooted tree with hollow) shows the TWO original fallback buttons: 'Присядете отдохнуть (167)' and 'Пройдете мимо (452)'. The gated treasure-dig button must be HIDDEN.",
        "commit": "group_6_bandit_tip",
    },
    {
        "id": "bandit_tip_sec19_WITH_knowledge",
        "target": 19,
        "must_visit": [385],
        "what_to_check": "After visiting sec.385, sec.19 shows THREE buttons including 'Копать под дуплом сухого дерева (929)'. Click → sec.929: +10 gold, +1 LUCK, and the pick-up dialog offers 'Свеча' and 'Серебряное кольцо'. This route is the only canonical entry to sec.929.",
        "commit": "group_6_bandit_tip",
    },
    # ── §600 sibling audit follow-ups ─
    {
        "id": "gold_ring_acq_sec1050",
        "target": 1050,
        "what_to_check": "At §1050 nothing is offered before the fight and Luck does not change. After defeating the Troll the 'Золотое кольцо' is offered and +1 LUCK applies (post_combat_items). Single nav choice → §383.",
        "commit": "group_6_post_audit_sibling_gold_ring",
    },
    {
        "id": "gold_ring_sec1164_NO_ring",
        "target": 1164,
        "what_to_check": "Without 'Золотое кольцо' in inventory, §1164 (Barlad Dert dialogue) shows only the TWO original choices: 'Выхватить меч и попробовать убить мага (776)' and 'Иначе вам придется просто стоять и смотреть (823)'. The gated ring-twist button must be HIDDEN.",
        "commit": "group_6_post_audit_sibling_gold_ring",
    },
    {
        "id": "gold_ring_sec1164_WITH_ring",
        "target": 1164,
        "must_visit": [1050],
        "what_to_check": "After defeating Тролль at §1050 (acquires gold ring), §1164 shows THREE choices including new gated 'Повернуть Золотое кольцо на пальце (1112)'. Click → §1112 canonical Barlad insta-kill: 'Вы поворачиваете на пальце золотое кольцо. Гром потрясает Замок до основания. Ваш противник замертво падает со стула — 81'. consume_on_use removes the ring from inventory after this single canonical use. This is THE THIRD canonical Barlad-defeat route.",
        "commit": "group_6_post_audit_sibling_gold_ring",
    },
    {
        "id": "orc_drop_sec462_content_fidelity",
        "target": 462,
        "what_to_check": "§462 auto_items now grants 3 gold + Игральная кость + Фляга с водой (matching canonical 'В кармане у Орка лежит 3 золотых и игральная кость' plus the pre-existing flask). HUD shows +3 gold notification. Pickup modal offers Фляга с водой + Игральная кость.",
        "commit": "group_6_post_audit_sibling_sec462",
    },
    # ── Group 18 letter-sum riddles ─
    {
        "id": "riddle1_acquisition_sec1131",
        "target": 1131,
        "what_to_check": "sec.1131 (cemetery riddle setup) should render the riddle widget instead of standard choice buttons. Text input + 'Ответить' button visible. No standard navigation choices shown. Manual test: type 'кладбище' + Enter → navigate to sec.992. Type wrong word 3 times → forced navigation to sec.1190 (canonical death by spiders). Russian alphabet sum for 'кладбище' = К(12)+Л(13)+А(1)+Д(5)+Б(2)+И(10)+Щ(27)+Е(6) = 76; 76+916 = 992.",
        "commit": "group_18_letter_riddle",
    },
    {
        "id": "riddle2_chain_sec992",
        "target": 992,
        "must_visit": [1131],
        "what_to_check": "sec.992 (spider's column riddle) should ALSO render riddle widget (the SECOND riddle). Reached only by correctly answering Riddle 1 at sec.1131. Three buttons visible: input + 'Ответить' + 'Уйти в другую комнату (1123)' (canonical exit option per FB2 'уходите — 1123'). Manual test: type 'смерть' + Enter → sec.932 (spider gives larvae + dice roll). Type wrong 3 times → sec.1123 (NOT death, just exit). Click manual-exit button → sec.1123 immediately. Russian alphabet sum for 'смерть' = С(19)+М(14)+Е(6)+Р(18)+Т(20)+Ь(30) = 107; 107+825 = 932.",
        "commit": "group_18_letter_riddle",
    },
    {
        "id": "riddle_anti_cheat_data_inspection",
        "target": 1131,
        "what_to_check": "Open browser devtools → inspect game_structure.js. sec.1131 should show riddle config with modifier:916 and valid_targets:[992]; sec.992 should show modifier:825 and valid_targets:[932]. The first answer never appears in game_structure.js or game_logic.js, comments included; the second occurs only inside the canon item name «Смерть Орков», which reveals nothing. Confirms anti-cheat-by-design — math sum is one-way; cannot recover answer from data.",
        "commit": "group_18_letter_riddle",
    },
    {
        "id": "riddle_mobile_no_zoom",
        "target": 1131,
        "what_to_check": "On iOS Safari (or mobile emulation): focus the riddle input. Page should NOT zoom in on focus (which would break PWA layout). #riddle-input has font-size:22px in CSS, well above the 16px iOS zoom threshold. Also: autocomplete=off, autocorrect=off, spellcheck=false prevent mobile keyboard suggestions from polluting input.",
        "commit": "group_18_letter_riddle",
    },
    # ── Group 18: Letter-sum riddle engine (May 2026, ChatGPT design) ─
    {
        "id": "riddle1_kladbishche_success",
        "target": 1131,
        "what_to_check": "§1131 (spider cemetery riddle) should render the riddle widget — text input + 'Ответить' button, NOT standard choice buttons. Type 'кладбище' (sum 76 + 916 = §992) and press Enter or click 'Ответить'. Navigation → §992 (canonical success). §992 then chains a second riddle widget. Anti-cheat: 'кладбище' string never appears in code/data.",
        "commit": "group_18_letter_riddle",
    },
    {
        "id": "riddle1_wrong_answer_attempts",
        "target": 1131,
        "what_to_check": "Type a wrong word (e.g. 'ошибка') in §1131 input. Expected behaviour: input shakes red, feedback shows 'Неверно. Осталось попыток: 2'. After 3 wrong submissions, forced navigation → §1190 (canonical spider death). S.riddle_attempts is reset to 0 between paragraphs.",
        "commit": "group_18_letter_riddle",
    },
    {
        "id": "riddle2_smert_success",
        "target": 992,
        "what_to_check": "§992 (spider column riddle) renders riddle widget with manual exit button 'Уйти в другую комнату (1123)'. Type 'смерть' (sum 107 + 825 = §932). Navigation → §932 canonical success: 'Верно, ты угадал, смерть деньгами не подкупишь, — говорит паук, — ты заслужил награды' (spider larvae one-shot items granted via dice roll, then →§1123).",
        "commit": "group_18_letter_riddle",
    },
    {
        "id": "riddle2_manual_exit",
        "target": 992,
        "what_to_check": "§992 shows manual exit button per canonical 'уходите — 1123'. Click → §1123 directly without attempt counter increment. Different from §1131 which has NO manual exit (canonical forces 3-attempt death).",
        "commit": "group_18_letter_riddle",
    },
    # ── Group 17: spell-hook fixes (May 2026, post-Gemini manual audit) ─
    {
        "id": "group17_sec93_LEVITATION_marsh",
        "target": 93,
        "what_to_check": "§93 marsh rescue: with Levitation the button 'Использовать заклятие Левитации (130)' spends one charge and leads to §130. With the flying carpet in the bag (§227 → 529, §193, §342) the Levitation way is usable with the suffix «— на ковре-самолёте» and no charge is spent (group_107 C1-017); without Levitation and without the carpet the adventure ends there (group_105: a paragraph whose every way is unusable).",
        "commit": "group_17_spell_hooks",
    },
    {
        "id": "group17_sec329_LEVITATION_sinkhole",
        "target": 329,
        "what_to_check": "§329 sinkhole: the way to §432 spends a Levitation charge. With the flying carpet in the bag (§227 → 529, §193, §342) the Levitation way is usable with the suffix «— на ковре-самолёте» and no charge is spent (group_107 C1-017); without Levitation and without the carpet the adventure ends there (group_105: a paragraph whose every way is unusable).",
        "commit": "group_17_spell_hooks",
    },
    {
        "id": "group17_sec521_LEVITATION_bog",
        "target": 521,
        "what_to_check": "§521 bog rescue: the way to §326 spends a Levitation charge. With the flying carpet in the bag (§227 → 529, §193, §342) the Levitation way is usable with the suffix «— на ковре-самолёте» and no charge is spent (group_107 C1-017); without Levitation and without the carpet the adventure ends there (group_105: a paragraph whose every way is unusable).",
        "commit": "group_17_spell_hooks",
    },
    {
        "id": "group17_sec705_LEVITATION_window_flight",
        "target": 705,
        "what_to_check": "§705 castle window: 'Вылетите в окно, наложив заклятие… (905)' spends a Levitation charge; the two doors (892, 1059) stay open to anyone. With the flying carpet the window is usable «— на ковре-самолёте», no charge spent (group_107 C1-017).",
        "commit": "group_17_spell_hooks",
    },
    {
        "id": "group17_sec935_LEVITATION_pit_escape",
        "target": 935,
        "what_to_check": "§935 stone pit: the single Levitation way (469) spends a charge. With the flying carpet in the bag (§227 → 529, §193, §342) the Levitation way is usable with the suffix «— на ковре-самолёте» and no charge is spent (group_107 C1-017); without Levitation and without the carpet the adventure ends there (group_105: a paragraph whose every way is unusable).",
        "commit": "group_17_spell_hooks",
    },
    {
        "id": "group17_sec308_FORCE_combat_transition",
        "target": 308,
        "what_to_check": "The Force charge is spent on §208 → §308 (the cast). §308 → §1175 carries the +2 into the fight without a second charge (a combat_mod bridge); the fight at §1175 starts with +2 СИЛА УДАРА.",
        "commit": "group_17_spell_hooks",
    },
    {
        "id": "group17_sec596_SWIMMING_lake",
        "target": 596,
        "what_to_check": "§596 lake crossing: the Swimming way (57) spends a charge, the Levitation way (579) too; the shore path (171) is free. With the diving suit the Swimming way is usable «— в водолазном костюме», no charge spent (group_107 C1-062); the carpet stands in for Levitation.",
        "commit": "group_17_spell_hooks",
    },
    {
        "id": "group17_sec698_SWIMMING_second_cast",
        "target": 698,
        "what_to_check": "§698 the underground current: 'Продолжить (813)' needs a second Swimming charge. Without it the diving suit stands in for Swimming, or 'Помощь рыбки' offers 'Позвать на помощь Золотую рыбку (713)' → the shore (group_107 C1-041); with none of them the adventure ends.",
        "commit": "group_17_spell_hooks",
    },
    {
        "id": "group17_sec415_HEALING_bear_cub_with_label_fix",
        "target": 415,
        "what_to_check": "§415 bear cub healing: choice label fixed from malformed 'Использовать Золотой браслет (84)' to canonical 'Истратить заклятие Исцеления на медвежонка (84)'. Now consumes HEALING charge on click → §84. Without HEALING, only fallback to §197 (she-bear combat).",
        "commit": "group_17_spell_hooks",
    },
    # ── Group 19: combat-modal spell engine (FORCE/WEAKNESS) ─
    {
        "id": "group19_force_in_combat_sec197",
        "target": 197,
        "what_to_check": "§197 she-bear combat: open combat modal. If player has FORCE charges, '💪 Заклятие Силы [N]' button visible alongside '👤 Заклятие Копии [N]' and '🫀 Заклятие Слабости [N]'. Click FORCE → +2 СИЛА УДАРА for whole combat (visible in attack log), spell budget decremented by 1, button hides. Same combat math applies for remaining rounds.",
        "commit": "group_19_combat_modal_spells",
    },
    {
        "id": "group19_weakness_in_combat_sec456",
        "target": 456,
        "what_to_check": "§456 Giant Spider combat: WEAKNESS button visible. Click → -2 to enemy attack for whole combat. Enemy log shows '2к6(X) + skill -2 = total' format for remaining rounds. Spell budget -1, button hides.",
        "commit": "group_19_combat_modal_spells",
    },
    {
        "id": "group19_force_weakness_combined_sec717",
        "target": 717,
        "what_to_check": "§717 2-goblin combat: cast both FORCE and WEAKNESS in same combat. Both buffs persist for remaining rounds. Player attack +2, enemy attack -2 (net +4 advantage per round). Both buttons hide after single cast each.",
        "commit": "group_19_combat_modal_spells",
    },
    {
        "id": "group19_werewolf_only_copy_sec506",
        "target": 506,
        "what_to_check": "§506 werewolf combat: combat_spells_allowed=['COPY'] means only Copy button visible, FORCE and WEAKNESS buttons hidden even if player has charges. Per canon: 'Сражаться с Оборотнем можно только обычным оружием или с помощью заклятия Копии.'",
        "commit": "group_19_combat_modal_spells",
    },
    {
        "id": "group19_arena_only_force_sec950",
        "target": 950,
        "what_to_check": "§950 arena goblin combat: combat_spells_allowed=['FORCE','HEALING'] - the Force button and the Healing button (+8 STAMINA) are shown, Weakness and Copy are hidden. Per canon: 'можете использовать заклятие Силы и Исцеления'. Entered in English the fight shows «Strike!» and «💚 Healing Spell +8 [N]» (the language is chosen in the menu before the fight - the combat window is modal).",
        "commit": "group_19_combat_modal_spells",
    },
    # ── group_107 ──
    {
        "id": "key40_bear_key_sec835",
        "target": 835,
        "must_visit": [612],
        "what_to_check": "With 'Ключ медведя' (§612) and no Levitation, sec.835 offers 'Открыть дверь ключом (875)' → §875 → rescue at §1060 (group_107 C1-036 / C1-046). Without a +40 key, Levitation or Pegasus the walls close in and the adventure ends.",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "key40_all_key_sec302",
        "target": 302,
        "must_visit": [795],
        "what_to_check": "With 'Ключ «Всё»' (§795) sec.302 offers the hidden door (342); §342 offers the flying carpet for the bag (group_107 C1-019 / C1-044).",
        "state_route": "1) Hash-load #795: the pick-up dialog offers 'Ключ «Всё»' - take it, «Готово» (autosave).\n2) Hash-load #302.\n3) Verify the hidden door (342) as described above; at §342 the carpet is offered.",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "copper_ring_sec129",
        "target": 129,
        "must_visit": [88],
        "what_to_check": "With the copper ring (§88 - take it in the pick-up dialog) the fight at §129 offers «💍 Надеть медное кольцо и пройти мимо»: the hero slips past to 568 without a fight, no bronze whistle is offered (group_107 C1-007). The ring is never offered against ghosts and spirits (§618).",
        "state_route": "1) Hash-load #88: the pick-up dialog offers the copper ring - take it, «Готово».\n2) Hash-load #129.\n3) Verify the ring button and the pass to 568 as described above.",
        "commit": "group_107",
    },
    # ── group_111 ──
    {
        "id": "ring_sec182_keeps_the_suit_condition",
        "target": 182,
        "must_visit": [88],
        "what_to_check": "With the ring «Кольцо» (§88) and no diving suit the fight at §182 offers «💍 Надеть медное кольцо и пройти мимо»; after it only the spell ways (unavailable without charges) and «💍 Пройти мимо (589)» - no way to §1004 «in the diving suit». With the suit (§1214) «Может, у вас есть Водолазный костюм (1004)» is offered too (group_111 RC-01).",
        "state_route": "1) Hash-load #88: take the ring in the pick-up dialog, «Готово».\n2) Hash-load #182 and press the ring button.\n3) Verify the ways as described; then take the suit at #1214 and repeat.",
        "commit": "group_111",
    },
    # ── group_111 ──
    {
        "id": "ring_sec1177_doors_without_trophies",
        "target": 1177,
        "must_visit": [88],
        "what_to_check": "With the ring at §1177 the hero slips past the two goblins to one of the three doors (246 / 393 / 725), not to their card table (§358): no cards offered. A victory by the sword still offers the cards at §358. Likewise §588 with the ring leads only to the building (845), not into the guardhouse with the goblins' stakes (group_111 RC-02).",
        "state_route": "1) Hash-load #88: take the ring, «Готово».\n2) Hash-load #1177, press the ring button, choose a door.\n3) Verify as described; separately hash-load #588 and press the ring button.",
        "commit": "group_111",
    },
    # ── group_112 ──
    {
        "id": "heal_button_closes_the_spell_way_sec415",
        "target": 415,
        "what_to_check": "With exactly one Healing charge and STAMINA below the maximum press «💚 Исцеление» in the sidebar: «Истратить заклятие Исцеления на медвежонка (84)» becomes unavailable at once and a click on it stays on §415 (group_112 C5-001). The same at §76 for «…отдать заклятие (487)».",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "bag_discard_ends_sec643",
        "target": 643,
        "must_visit": [335],
        "what_to_check": "Carry the fire extinguisher (§335) into §643 and throw it out of the bag (🗑 in the sidebar): «† Гибель» opens at once, not an empty list until F5 (group_112 C5-002 / G08).",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "won_fight_pickup_reload_sec233",
        "target": 233,
        "what_to_check": "Win the fight, choose «…(19)», take the bronze whistle in the pick-up dialog, press F5 before «Готово»: the dialog opens again with the copper key and the fight is not offered again; «Готово» leads to §19 (group_112 C5-003 / G03).",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "twelve_eyes_sec860",
        "target": 860,
        "must_visit": [457,468,742],
        "what_to_check": "Two eyes a knight (the author's decision, 2026-11-30): the black pearl at §468 gives 4 eyes, at §742 8 - twelve; at §860 only «Имеются 12 глаз Зеленых рыцарей (196)» is offered, and without twelve only 1034 (group_112 G01, G02).",
        "state_route": "1) Hash-load #457: take the black pearl.\n2) Hash-load #468: «⚫ Зажать чёрную жемчужину (482)» - four eyes.\n3) Hash-load #742: the pearl again - twelve, the pearl goes out.\n4) Hash-load #860: only (196).",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "forgotten_spell_sec275",
        "target": 275,
        "must_visit": [522,648],
        "what_to_check": "After the children's secret (§522) and the enchanted water (§648) the fireball at §275 cannot be turned back - the spell is forgotten, «† Гибель»; with Fire only spent (not forgotten) «Обратить огненный шар на шпиона (523)» is offered (group_112 G04).",
        "state_route": "1) Hash-load #522 (the secret).\n2) Hash-load #648 (the water).\n3) Hash-load #275: no way to 523.",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "robbed_bag_sec642",
        "target": 642,
        "what_to_check": "With a sword in hand, the children's secret or the old man's door knowledge, reach §642: the bag and the money are gone; the knowledge, the story flags (the dead merchant) and the things worn outside the bag stay (group_112 G05).",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "ring_orc_sec942",
        "target": 942,
        "must_visit": [88],
        "what_to_check": "With the ring (§88): from §87 «Будете драться с ним (942)» there is no ring button at §942; from §544 «Пройдёте мимо, ничего не сказав (942)» there is (group_112 G06).",
        "state_route": "1) Hash-load #88: take the ring.\n2) Hash-load #87 and choose (942): no ring.\n3) Hash-load #544 and choose (942): the ring button.",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "ring_tower_sec722",
        "target": 722,
        "must_visit": [88],
        "what_to_check": "With the ring at §722 (the eagle met in the flight) «💍 Надеть медное кольцо и пройти мимо» leaves all four windows 684 / 907 / 1075 / 836 (group_112 G07).",
        "state_route": "1) Hash-load #88: take the ring.\n2) Hash-load #722 and press the ring button.",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "desk_arrow_sec724",
        "target": 724,
        "what_to_check": "Take the gold arrow from the desk at §724, push it into the door at §893 → 1079, come back to §724: the desk does not offer the arrow again - only the rope if it was left (group_112 G09).",
        "state_route": "1) Hash-load #724: take the arrow (and the rope), «Готово».\n2) Go #980 → #893 → (1079).\n3) Hash-load #724: nothing (or only the rope) on offer.",
        "commit": "group_112",
    },
    # ── group_112 ──
    {
        "id": "dice_table_full_bag_sec958",
        "target": 958,
        "what_to_check": "With a full bag win at the dice table (§1212 → 1062 → 887 → 958): the four apples come in the pick-up dialog - make room, eat one on the spot or leave them (group_112 G10). A full Orc's flask staked at §1212 and won back at §931 is full again (G11).",
        "commit": "group_112",
    },
    # ── group_107 ──
    {
        "id": "black_pearl_sec468",
        "target": 468,
        "must_visit": [457],
        "what_to_check": "With the black pearl (§457) §468 offers «⚫ Зажать чёрную жемчужину между ладонями (482)» before the lance strike: STAMINA intact, «Глаза Зелёных рыцарей ×2» in the bag (four eyes to a bag place). Twelve eyes open §860 → 196 (group_107 C1-029 / C1-030 / C1-048).",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "flying_carpet_sec980",
        "target": 980,
        "must_visit": [227,529],
        "what_to_check": "Take the flying carpet at §227 («…(529)»). Without Levitation, §980 offers «Вылететь из окна (780) — на ковре-самолёте»: usable, no charge spent, the carpet stays (group_107 C1-017).",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "diving_suit_sec614",
        "target": 614,
        "must_visit": [1214],
        "what_to_check": "At §1214 the pick-up dialog offers the diving suit: +1 LUCK only when it is taken (once). Without spells, §614 «…Плавания или Левитации (581)» is usable «— в водолазном костюме» (group_107 C1-062).",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "spell_picker_sec76",
        "target": 76,
        "what_to_check": "With two kinds of spells (e.g. Levitation and Fire), «Согласиться и отдать заклятие за перстень (487)» opens a picker: the reader chooses which charge goes; «Отмена» closes it (group_107 C1-005). With one kind the charge goes at once.",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "money_stakes_sec1212",
        "target": 1212,
        "what_to_check": "§1212 offers «Поставить 2 / 4 / 8 золотых (1062)» (as at §826) and the stake picker for a thing from the bag; the dragon's liver is not among the stakes (group_107 C1-061 / C1-024). A picked stake opens a new betting round.",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "flee_in_combat_sec455",
        "target": 455,
        "what_to_check": "In the fight a «🏃 …» button flees to §733 for −2 STAMINA once (§733 adds nothing more, group_107 C1-028); the button leaves with the fight.",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "spell_reflect_sec3",
        "target": 3,
        "must_visit": [522],
        "what_to_check": "With the children's secret (§522: 'Секрет обращения заклятий') and Weakness known, §3 offers «Обратить заклятие Слабости на шпиона (3)»: the spy's −2 lands on him (group_107 C1-031). Without the secret the button is not shown.",
        "commit": "group_107",
    },
    # ── group_107 ──
    {
        "id": "fish_help_sec203_failed_roll",
        "target": 203,
        "must_visit": [13],
        "what_to_check": "With 'Помощь рыбки' (§13), fail the luck roll at §203: the luck window offers «Продолжить» (not «Конец приключения»), then «Позвать на помощь Золотую рыбку (218)» (group_107 C1-015). Without the fish a failed roll ends the adventure.",
        "state_route": "1) Hash-load #13 and click the only nav choice to sec.639: 'Помощь рыбки' is learned on that click (autosave).\n2) Hash-load #203, test the luck and fail the roll (or roll until it fails on a fresh hero).\n3) Verify «Продолжить» and then the fish button (218) as described above.",
        "commit": "group_107",
    },
    # ── group_109 ──
    {
        "id": "secret_door_sec70",
        "target": 70,
        "must_visit": [76],
        "what_to_check": "With the old man's secret (§76), §70 offers «Открыть потайную дверцу, о которой рассказал старичок (1145)» → §1145. His advice «Напоследок держись поправее» is §452 «Направо по лесу… (70)». The gates §56 / §205 have no such door (the author's decision, group_109 CT3-AUTH-01).",
        "commit": "group_109",
    },
    # ── group_108 ──
    {
        "id": "victory_exits_sec388",
        "target": 388,
        "what_to_check": "Win the fight with a Fire charge held: after the victory only 94 / 1098 / 1196 remain - no «Огонь (450)», no Copy, no talisman or silver vessel (group_108 C2-007: the ways before a fight are gone after the win).",
        "commit": "group_108",
    },
    # ── group_108 ──
    {
        "id": "pickup_dialog_F5_sec1214",
        "target": 1214,
        "what_to_check": "With the pick-up dialog open press F5: the dialog opens again with the diving suit (group_108 C2-008). «Готово» without taking it is final: F5 does not offer the suit again (group_111 RC-03). In a fresh entry take it: +1 LUCK. On a phone «+ Взять» and 🗑 are 44 px targets (group_111 NOV19-GAME-02).",
        "commit": "group_108",
    },
    # ── group_108 ──
    {
        "id": "hash_entry_sec146",
        "target": 146,
        "what_to_check": "After any move type #146 in the address bar: §146 shows both exits (933, 1054) and does not end the adventure (group_108 C2-004: a hash entry forgets where the hero came from).",
        "commit": "group_108",
    },
    # ── group_108 ──
    {
        "id": "eaten_food_gate_sec597",
        "target": 597,
        "what_to_check": "With one food in the bag and STAMINA below the maximum, eat it with 🍴 in the bag: the food exit (85) disappears at once, without F5 (group_108 C2-006).",
        "commit": "group_108",
    },
    # ── group_108 ──
    {
        "id": "riddle_hyena_en_sec435",
        "target": 435,
        "what_to_check": "In English, without the §337 encounter, «hyena» → §100 (the lie is found out); after it → §66. «hedgehog» is not accepted (group_108 C2-014 / CT2-020).",
        "commit": "group_108",
    },
    # ── group_109 ──
    {
        "id": "riddle_articles_fr_sec1113",
        "target": 1113,
        "what_to_check": "In French «la toile» → §1131 and there «le cimetière» → §992: an answer typed with its article, as §28 teaches it, is accepted; a wrong word with an article is not (group_109 C3-FR-001). Typed in quotes («la toile») it counts too (group_111 RC-04).",
        "commit": "group_109",
    },



















]


# ─────────────────────────────────────────────────────────────────────────────
# Output rendering
# ─────────────────────────────────────────────────────────────────────────────

def render_path(start: int, path: list[tuple[int, str]]) -> str:
    """Render a path as a numbered click-list."""
    if not path:
        return f"  (already at §{start} — no clicks needed)"
    lines = [f"  Start at §{start}."]
    cursor = start
    for i, (target, label) in enumerate(path, 1):
        lines.append(f"    {i:>2}. From §{cursor}: click '{label} → §{target}'")
        cursor = target
    return '\n'.join(lines)


def main() -> int:
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(f"Repo root: {repo_root}", file=sys.stderr)

    gd = load_gd(repo_root)
    print(f"Loaded GD: {len(gd)} paragraphs", file=sys.stderr)

    basic_graph = build_basic_graph(gd)
    full_graph = build_full_graph(gd)
    print(f"Basic graph: {sum(len(v) for v in basic_graph.values())} edges from {len(basic_graph)} paragraphs", file=sys.stderr)

    out_lines = [
        "# Smoke-test paths",
        "",
        "Auto-generated by `scripts/find_smoke_paths.py`. Lists the click-by-click",
        "sequence to reach each paragraph that needs manual verification after the",
        "recent series of audit-driven commits. Run after Ctrl+Shift+R hard refresh",
        "of `dist/dungeons-of-the-black-castle.html`.",
        "",
        "Conventions:",
        "  - Paths are BFS-shortest in the unconditional choice graph (luck-rolls,",
        "    combat-conditions, inventory-conditions, and post-combat choices are",
        "    skipped when finding intermediate routes — those are the very things",
        "    the smoke test verifies, so we don't pre-commit to taking them).",
        "  - 'must_visit' scenarios chain BFS through specific waypoints so the",
        "    player has the right inventory state by the time they reach the",
        "    target paragraph.",
        "  - Some target paragraphs need the player to engage in a fight or fail",
        "    a luck roll to reach the verification state — those steps are",
        "    described in the 'what to check' line, not in the click list.",
        "  - 'State route' scenarios have no click path at all: the acquisition",
        "    branch never reconnects to the consumer in the choices graph",
        "    (paragraph-arithmetic mechanics modelled as inventory gates). They",
        "    are still fully testable: the engine autosaves on every paragraph",
        "    render and applies first-visit auto_items on render, so appending",
        "    #N to the URL and reloading (F5) restores the save at that",
        "    paragraph with all entry grants applied (things are offered in the pick-up",
        "    dialog - take them). Each such scenario lists",
        "    its exact hash-hops in place of a click list.",
        "",
    ]

    failures: list[str] = []
    state_routed: list[str] = []
    success_count = 0

    for sc in SCENARIOS:
        sid = sc["id"]
        target = sc["target"]
        check = sc["what_to_check"]
        must_visit = sc.get("must_visit")
        commit = sc.get("commit", "?")

        path = bfs(basic_graph, 1, target, must_visit=must_visit)
        graph_used = "basic"
        if path is None:
            path = bfs(full_graph, 1, target, must_visit=must_visit)
            graph_used = "full"

        out_lines.append(f"## {sid}")
        out_lines.append("")
        out_lines.append(f"**Target:** §{target}")
        out_lines.append("")
        out_lines.append(f"**Commit:** `{commit}`")
        out_lines.append("")
        if must_visit:
            out_lines.append(f"**Must visit first:** {', '.join('§' + str(w) for w in must_visit)}")
            out_lines.append("")
        out_lines.append(f"**What to check:** {check}")
        out_lines.append("")
        out_lines.append("**Path:**")
        out_lines.append("")
        if path is None and sc.get("state_route"):
            out_lines.append("  >> STATE ROUTE (no click path exists — see Conventions):")
            out_lines.append("")
            for step in sc["state_route"].split("\n"):
                out_lines.append("  " + step)
            state_routed.append(f"{sid}: §1 → §{target}" + (
                f" via {must_visit}" if must_visit else ""))
        elif path is None:
            out_lines.append(f"  ❌ NO PATH FOUND from §1 to §{target}" + (
                f" via " + ", ".join(f"§{w}" for w in must_visit) if must_visit else ""))
            failures.append(f"{sid}: §1 → §{target}" + (
                f" via {must_visit}" if must_visit else ""))
        else:
            out_lines.append("```")
            out_lines.append(render_path(1, path))
            out_lines.append("```")
            out_lines.append(f"  ({len(path)} clicks total, graph: {graph_used})")
            success_count += 1
        out_lines.append("")
        out_lines.append("---")
        out_lines.append("")

    out_lines.append("")
    out_lines.append("## Summary")
    out_lines.append("")
    out_lines.append(f"- Scenarios with paths found: **{success_count} / {len(SCENARIOS)}**")
    out_lines.append(f"- Scenarios with state routes (hash-navigation setup): **{len(state_routed)}**")
    out_lines.append(f"- Scenarios needing manual route discovery: **{len(failures)}**")
    if state_routed:
        out_lines.append("")
        out_lines.append("### State-routed (no click path by design):")
        out_lines.append("")
        for f in state_routed:
            out_lines.append(f"  - {f}")
        out_lines.append("")
    if failures:
        out_lines.append("")
        out_lines.append("### Manual routing required for:")
        out_lines.append("")
        for f in failures:
            out_lines.append(f"  - {f}")
        out_lines.append("")
        out_lines.append(
            "These targets are unreachable from §1 via BFS through ordinary "
            "(non-luck, non-combat-conditional, non-inventory-conditional, "
            "non-post-combat) choices. They typically need either: combat "
            "victory at an intermediate paragraph, a successful luck roll, or "
            "passage through a paragraph-arithmetic branch (the §13 fish, §140 "
            "key, etc. — see group_6 in text_corrections.json). Manual route "
            "discovery via the FB2 source is needed for these."
        )

    out_path = os.path.join(repo_root, 'SMOKE_TEST_PATHS.md')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out_lines))

    print(f"\nWrote {out_path}", file=sys.stderr)
    print(f"  Scenarios: {len(SCENARIOS)}", file=sys.stderr)
    print(f"  Paths found: {success_count}", file=sys.stderr)
    print(f"  Manual routing required: {len(failures)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
