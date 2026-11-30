# Data changes 7fdf978..434aca8

Paragraph-level changes of `src/game_structure.js` (GD; one line in the file, so a text diff is useless) and of `src/registries/items.json`. Each line: the key and its value before → after (compact JSON). The registry `assets/text_corrections.json` (groups 107–111) explains every change.

## src/game_structure.js
113 paragraphs changed.


### §3
- `choices`: `[{"target":523,"post_combat":true}]` → `[{"target":523,"post_combat":true},{"target":3,"combat_mod":"REFLECT_WEAKNESS","inventory_condition":"spell_reflect","spell_known":"WEAKNESS"}]`

### §46
- `combat_spells_allowed`: (absent) → `[]`
- `ring_pass`: (absent) → `[523]`
- `pearl`: (absent) → `{"to":482,"eyes":2}`

### §56
- `choices`: `[{"target":146,"inventory_condition":"castle_password"},{"target":1201,"inventory_missing":"castle_password"},{"target":37,"inventory_missing":"castle_password"},{"target":516,"inventory_missing":"castle_password"},{"target":700,"inventory_missing":"castle_password"},{"target":1145,"inventory_condition":"secret_door"}]` → `[{"target":146,"inventory_condition":"castle_password"},{"target":1201,"inventory_missing":"castle_password"},{"target":37,"inventory_missing":"castle_password"},{"target":516,"inventory_missing":"castle_password"},{"target":700,"inventory_missing":"castle_password"},{"target":1145,"inventory_condition":"secret_door","retired":true}]`

### §58
- `ring_pass`: (absent) → `[580]`

### §63
- `auto_items`: `{"gold":10,"luck_sub":1,"flags":["merchant_loot"]}` → `{"gold":10,"luck_sub":1,"flags":["merchant_loot","merchant_dead"]}`

### §67
- `auto_items`: `{"food":[{"name":"dragon_liver","stamina":9}]}` → `{"items":[{"food":"dragon_liver","stamina":9}]}`

### §70
- `choices`: `[{"target":205},{"target":525}]` → `[{"target":205},{"target":525},{"target":1145,"inventory_condition":"secret_door"}]`

### §73
- `ring_pass`: (absent) → `[77]`

### §76
- `choices`: `[{"target":1145,"retired":true},{"target":487,"spell_any":["LEVITATION","FIRE","ILLUSION","FORCE","WEAKNESS","COPY","HEALING","SWIMMING"],"spell_choice":true},{"target":560}]` → `[{"target":1145,"retired":true},{"target":487,"spell_any":["LEVITATION","FIRE","ILLUSION","FORCE","WEAKNESS","COPY","HEALING","SWIMMING"],"spell_choice":true,"no_substitute":true},{"target":560}]`

### §87
- `choices`: `[{"target":141},{"target":544}]` → `[{"target":942},{"target":544}]`

### §91
- `choices`: `[{"target":131,"inventory_condition":["black_castle_key","signet"]},{"target":671}]` → `[{"target":131,"inventory_condition":["black_castle_key","signet","bear_key","all_key"]},{"target":671}]`

### §94
- `choices`: `[{"target":989,"inventory_missing":"barlad_dead"},{"target":1098},{"target":1196}]` → `[{"target":989,"inventory_missing":"barlad_dead","retired":true},{"target":1098},{"target":1196}]`

### §96
- `ring_pass`: (absent) → `[45]`
- `pearl`: (absent) → `{"eyes":1}`

### §108
- `choices`: `[{"target":158,"inventory_condition":"thread_ball"},{"target":485},{"target":64}]` → `[{"target":158,"inventory_condition":"thread_ball"},{"target":485,"consume_on_use":"thread_ball"},{"target":64,"consume_on_use":"thread_ball"}]`

### §129
- `ring_pass`: (absent) → `[568]`

### §131
- `ring_pass`: (absent) → `[1029,791,836,907,1075]`

### §132
- `choices`: `[{"target":132,"purchase":true,"gold_cost":1,"grants_stamina":2},{"target":132,"purchase":true,"gold_cost":1,"grants_food":{"name":"apple","stamina":2}},{"target":132,"purchase":true,"gold_cost":2,"grants_stamina":3},{"target":132,"purchase":true,"gold_cost":2,"grants_food":{"name":"tangerine","stamina":3}},{"target":132,"purchase":true,"gold_cost":1,"grants_stamina":2},{"target":132,"purchase":true,"gold_cost":1,"grants_food":{"name":"orange","stamina":2}},{"target":132,"purchase":true,"gold_cost":2,"grants_stamina":3},{"target":132,"purchase":true,"gold_cost":2,"grants_food":{"name":"banana","stamina":3}},{"target":132,"purchase":true,"gold_cost":1,"grants_stamina":2},{"target":132,"purchase":true,"gold_cost":1,"grants_food":{"name":"pear","stamina":2}},{"target":132,"purchase":true,"gold_cost":2,"grants_stamina":4},{"target":132,"purchase":true,"gold_cost":3,"grants_stamina":4},{"target":132,"purchase":true,"gold_cost":3,"grants_food":{"name":"cheese","stamina":4}},{"target":132,"purchase":true,"gold_cost":3,"grants_stamina":5},{"target":132,"purchase":true,"gold_cost":3,"grants_food":{"name":"sausage","stamina":5}},{"target":132,"purchase":true,"gold_cost":3,"grants_stamina":4},{"target":132,"purchase":true,"gold_cost":3,"grants_food":{"name":"bread","stamina":4}},{"target":132,"purchase":true,"gold_cost":4,"grants_stamina":6},{"target":132,"purchase":true,"gold_cost":4,"grants_food":{"name":"meat","stamina":6}},{"target":132,"purchase":true,"gold_cost":4,"flask_fill":"full"},{"target":132,"purchase":true,"gold_cost":2,"flask_fill":"half"},{"target":132,"purchase":true,"gold_cost":0,"flask_fill":"water"},{"target":132,"purchase":true,"gold_cost":7,"grants_bag_size":9},{"target":354},{"target":314}]` → `[{"target":132,"purchase":true,"gold_cost":1,"grants_stamina":2},{"target":132,"purchase":true,"gold_cost":1,"grants_food":{"name":"apple","stamina":2}},{"target":132,"purchase":true,"gold_cost":2,"grants_stamina":3},{"target":132,"purchase":true,"gold_cost":2,"grants_food":{"name":"tangerine","stamina":3}},{"target":132,"purchase":true,"gold_cost":1,"grants_stamina":2},{"target":132,"purchase":true,"gold_cost":1,"grants_food":{"name":"orange","stamina":2}},{"target":132,"purchase":true,"gold_cost":2,"grants_stamina":3},{"target":132,"purchase":true,"gold_cost":2,"grants_food":{"name":"banana","stamina":3}},{"target":132,"purchase":true,"gold_cost":1,"grants_stamina":2},{"target":132,"purchase":true,"gold_cost":1,"grants_food":{"name":"pear","stamina":2}},{"target":132,"purchase":true,"gold_cost":2,"grants_stamina":4},{"target":132,"purchase":true,"gold_cost":3,"grants_stamina":4},{"target":132,"purchase":true,"gold_cost":3,"grants_food":{"name":"cheese","stamina":4}},{"target":132,"purchase":true,"gold_cost":3,"grants_stamina":5},{"target":132,"purchase":true,"gold_cost":3,"grants_food":{"name":"sausage","stamina":5}},{"target":132,"purchase":true,"gold_cost":3,"grants_stamina":4},{"target":132,"purchase":true,"gold_cost":3,"grants_food":{"name":"bread","stamina":4}},{"target":132,"purchase":true,"gold_cost":4,"grants_stamina":6},{"target":132,"purchase":true,"gold_cost":4,"grants_food":{"name":"meat","stamina":6}},{"target":132,"purchase":true,"gold_cost":4,"flask_fill":"full"},{"target":132,"purchase":true,"gold_cost":2,"flask_fill":"half"},{"target":132,"purchase":true,"gold_cost":0,"flask_fill":"water"},{"target":132,"purchase":true,"gold_cost":7,"grants_bag_size":9},{"target":354},{"target":314,"inventory_missing":"merchant_dead"}]`

### §158
- `choices`: `[{"target":747},{"target":108}]` → `[{"target":747,"consume_on_use":"thread_ball"},{"target":108}]`

### §162
- `ring_pass`: (absent) → `[568]`

### §169
- `choices`: `[{"target":609},{"target":595}]` → `[{"target":609},{"target":595,"inventory_missing":["melon","watermelon"]}]`

### §170
- `auto_items`: (absent) → `{"stamina_add":4}`

### §174
- `choices`: `[{"target":986,"spell_choice":true},{"target":45,"post_combat":true}]` → `[{"target":986,"spell_choice":true,"spell_any":["LEVITATION","FIRE","ILLUSION","FORCE","WEAKNESS","COPY","HEALING","SWIMMING"],"no_substitute":true},{"target":45,"post_combat":true}]`
- `ring_pass`: (absent) → `[45]`
- `pearl`: (absent) → `{"eyes":1}`

### §177
- `ring_pass`: (absent) → `[181]`

### §182
- `ring_pass`: (absent) → `[841,904,1004,589]`

### §193
- `auto_items`: (absent) → `{"items":["flying_carpet"]}`

### §195
- `auto_items`: (absent) → `{"items":["goldfish"]}`

### §197
- `ring_pass`: (absent) → `[669]`

### §205
- `choices`: `[{"target":146,"inventory_condition":"castle_password"},{"target":345,"inventory_missing":"castle_password"},{"target":139,"inventory_missing":"castle_password"},{"target":445,"inventory_missing":"castle_password"},{"target":1145,"inventory_condition":"secret_door"}]` → `[{"target":146,"inventory_condition":"castle_password"},{"target":345,"inventory_missing":"castle_password"},{"target":139,"inventory_missing":"castle_password"},{"target":445,"inventory_missing":"castle_password"},{"target":1145,"inventory_condition":"secret_door","retired":true}]`

### §215
- `choices`: `[{"target":744},{"target":49},{"target":1090}]` → `[{"target":744},{"target":49},{"target":1090},{"target":175,"inventory_condition":"pass"}]`

### §235
- `ring_pass`: (absent) → `[228]`

### §239
- `choices`: `[{"target":143,"post_combat":true}]` → `[{"target":143,"post_combat":true},{"target":143,"inventory_condition":"spell_reflect","spell_known":"COPY"}]`

### §240
- `ring_pass`: (absent) → `[452]`

### §248
- `auto_items`: `{"items":["goldfish"]}` → (absent)

### §250
- `ring_pass`: (absent) → `[19]`

### §275
- `choices`: `[]` → `[{"target":523,"inventory_condition":"spell_reflect","spell_known":"FIRE"}]`

### §279
- `choices`: `[{"target":385},{"target":554}]` → `[{"target":385,"flask_condition":1},{"target":554}]`

### §302
- `choices`: `[{"target":206}]` → `[{"target":206},{"target":342,"inventory_condition":["black_castle_key","signet","bear_key","all_key"]}]`

### §306
- `choices`: `[{"target":412},{"target":424}]` → `[{"target":412},{"target":424},{"target":330,"inventory_condition":"book"}]`

### §335
- `choices`: `[{"target":434},{"target":225},{"target":452}]` → `[{"target":434,"retired":true},{"target":225,"retired":true},{"target":452}]`

### §342
- `auto_items`: (absent) → `{"items":["flying_carpet"]}`

### §350
- `choices`: `[{"target":238,"spell":"FIRE","spell_choice":true},{"target":341,"spell":"ILLUSION","spell_choice":true},{"target":137,"spell":"LEVITATION","spell_choice":true}]` → `[{"target":238,"spell":"FIRE","spell_choice":true},{"target":341,"spell":"ILLUSION","spell_choice":true},{"target":137,"spell":"LEVITATION","spell_choice":true,"no_substitute":true}]`

### §361
- `choices`: `[{"target":658},{"target":900}]` → `[{"target":658},{"target":900},{"target":321,"inventory_condition":"pass"}]`

### §365
- `stake_picker`: (absent) → `true`
- `stake_roll_target`: (absent) → `1062`
- `stake_exclude`: (absent) → `["dragon_liver"]`

### §366
- `choices`: `[{"target":416,"inventory_condition":"thread_ball"},{"target":483},{"target":549},{"target":473}]` → `[{"target":416,"inventory_condition":"thread_ball"},{"target":483,"consume_on_use":"thread_ball"},{"target":549},{"target":473,"consume_on_use":"thread_ball"}]`

### §368
- `pearl`: (absent) → `{"eyes":1}`

### §372
- `ring_pass`: (absent) → `[216]`

### §388
- `pearl`: (absent) → `{"eyes":3}`

### §399
- `choices`: `[{"target":325,"inventory_condition":"birdcage"},{"target":222}]` → `[{"target":325,"inventory_condition":"birdcage","consume_on_use":"birdcage"},{"target":222}]`

### §401
- `choices`: `[{"target":451,"inventory_condition":"thread_ball"},{"target":381},{"target":366}]` → `[{"target":451,"inventory_condition":"thread_ball"},{"target":381,"consume_on_use":"thread_ball"},{"target":366}]`

### §411
- `choices`: `[{"target":1053,"inventory_condition":"gold_arrow"},{"target":797},{"target":297},{"target":850},{"target":489,"inventory_all":["study_cupboard","study_mirror","study_maps"]}]` → `[{"target":1053,"inventory_condition":"gold_arrow","consume_on_use":"gold_arrow"},{"target":797},{"target":297},{"target":850},{"target":489,"inventory_all":["study_cupboard","study_mirror","study_maps"]}]`

### §429
- `ring_pass`: (absent) → `[502]`

### §437
- `choices`: `[{"target":1172,"spell":"FIRE","spell_choice":true},{"target":270,"spell":"FORCE","spell_choice":true},{"target":27,"spell":"WEAKNESS","spell_choice":true},{"target":1136,"spell":"COPY","spell_choice":true},{"target":230}]` → `[{"target":1172,"spell":"FIRE","spell_choice":true},{"target":270,"spell":"FORCE","spell_choice":true},{"target":27,"spell":"WEAKNESS","spell_choice":true},{"target":1136,"spell":"COPY","spell_choice":true},{"target":230},{"target":1136}]`

### §448
- `combat_spells_allowed`: (absent) → `[]`

### §468
- `choices`: `[{"target":482,"inventory_condition":"black_pearl"},{"target":46},{"target":160,"spell":"FORCE","spell_choice":true},{"target":39,"spell":"WEAKNESS","spell_choice":true},{"target":273,"spell":"COPY","spell_choice":true},{"target":368,"spell":"FIRE","spell_choice":true}]` → `[{"target":482,"inventory_condition":"black_pearl","retired":true},{"target":46,"stamina_cost":4},{"target":160,"spell":"FORCE","spell_choice":true,"stamina_cost":4},{"target":39,"spell":"WEAKNESS","spell_choice":true,"stamina_cost":4},{"target":273,"spell":"COPY","spell_choice":true,"stamina_cost":4},{"target":368,"spell":"FIRE","spell_choice":true,"stamina_cost":4}]`
- `auto_items`: `{"stamina_sub":4}` → (absent)
- `pearl`: (absent) → `{"to":482,"eyes":2}`

### §474
- `ring_pass`: (absent) → `[245]`

### §479
- `auto_items`: `{"items":["signet_emerald"]}` → `{"equip":{"item":"signet_emerald"}}`

### §505
- `ring_pass`: (absent) → `[613]`

### §522
- `auto_items`: `{"luck_add":1}` → `{"luck_add":1,"items":["spell_reflect"]}`

### §532
- `combat_spells_allowed`: (absent) → `["COPY"]`

### §536
- `has_copy_spell`: `true` → (absent)
- `ring_pass`: (absent) → `[452]`

### §550
- `auto_items`: `{"gold":3,"items":["dragon_claw","bronze_whistle"],"food":[{"name":"wine_bottle","stamina":4}]}` → `{"gold":3,"items":["dragon_claw","bronze_whistle",{"food":"wine_bottle","stamina":4}]}`

### §588
- `ring_pass`: (absent) → `[845]`

### §592
- `choices`: `[{"target":653,"inventory_condition":"flying_carpet","consume_on_use":"flying_carpet"},{"target":955}]` → `[{"target":653,"inventory_condition":"flying_carpet","consume_on_use":"flying_carpet"},{"target":955,"inventory_missing":"flying_carpet"}]`

### §600
- `auto_items`: `{"items":["flint","candle","white_arrow"]}` → `{"items":["flint","unlit_candle","white_arrow"]}`

### §612
- `auto_items`: `{"items":["copper_key","magic_bell"]}` → `{"items":["bear_key","magic_bell"]}`

### §617
- `ring_pass`: (absent) → `[594,17]`

### §621
- `choices`: `[{"target":782},{"target":1157}]` → `[{"target":782},{"target":1157},{"target":661,"inventory_condition":["black_castle_key","signet","bear_key","all_key"]}]`

### §625
- `choices`: `[{"target":919,"gold_condition":7,"gold_cost":7},{"target":919,"inventory_condition":"card_deck","consume_on_use":"card_deck"},{"target":919,"inventory_condition":"gold_amulet","consume_on_use":"gold_amulet"},{"target":919,"inventory_condition":"gold_whistle","consume_on_use":"gold_whistle"},{"target":919,"inventory_condition":{"item":"banana","count":4},"consume_on_use":{"item":"banana","count":4}},{"target":919},{"target":1142}]` → `[{"target":919,"gold_condition":7,"gold_cost":7},{"target":919,"inventory_condition":"card_deck","consume_on_use":"card_deck"},{"target":919,"inventory_condition":"gold_amulet","consume_on_use":"gold_amulet"},{"target":919,"inventory_condition":"gold_whistle","consume_on_use":"gold_whistle"},{"target":919,"inventory_condition":{"item":"banana","count":4},"consume_on_use":{"item":"banana","count":4}},{"target":919,"inventory_condition":["whole_sword","death_of_orcs"],"consume_on_use":{"any":["whole_sword","death_of_orcs"]}},{"target":1142}]`

### §628
- `ring_pass`: (absent) → `[1054]`

### §643
- `choices`: `[]` → `[{"target":225,"inventory_condition":"fire_extinguisher","consume_on_use":"fire_extinguisher"}]`

### §656
- `ring_pass`: (absent) → `[546]`
- `pearl`: (absent) → `{"eyes":1}`

### §684
- `choices`: `[{"target":1029,"post_combat":true},{"target":791,"post_combat":true},{"target":836,"post_combat":true,"spell":"LEVITATION"},{"target":907,"post_combat":true,"spell":"LEVITATION"},{"target":1075,"post_combat":true,"spell":"LEVITATION"}]` → `[{"target":1029,"post_combat":true},{"target":791,"post_combat":true},{"target":836,"post_combat":true,"spell":"LEVITATION"},{"target":907,"post_combat":true,"spell":"LEVITATION"},{"target":1075,"post_combat":true,"spell":"LEVITATION"},{"target":644,"inventory_condition":"pass"}]`
- `ring_pass`: (absent) → `[1029,791,836,907,1075]`

### §687
- `choices`: `[{"target":727,"inventory_condition":["black_castle_key","signet"]},{"target":1009}]` → `[{"target":727,"inventory_condition":["black_castle_key","signet","bear_key","all_key"]},{"target":1009}]`

### §694
- `choices`: `[{"target":734,"inventory_condition":["black_castle_key","signet"]},{"target":1046}]` → `[{"target":734,"inventory_condition":["black_castle_key","signet","bear_key","all_key"]},{"target":1046}]`

### §696
- `choices`: `[{"target":706,"inventory_condition":"candle"},{"target":1091},{"target":909}]` → `[{"target":706,"inventory_condition":"candle"},{"target":1091},{"target":909},{"target":706,"inventory_condition":{"all":["unlit_candle","flint"]},"inventory_missing":"candle"}]`

### §698
- `choices`: `[{"target":813,"spell":"SWIMMING"}]` → `[{"target":813,"spell":"SWIMMING"},{"target":713,"inventory_condition":"fish_help"}]`

### §717
- `ring_pass`: (absent) → `[583]`

### §722
- `ring_pass`: (absent) → `[684,907]`

### §733
- `auto_items`: `{"stamina_sub":2}` → (absent)

### §742
- `ring_pass`: (absent) → `[1074,1160]`
- `pearl`: (absent) → `{"eyes":4}`

### §757
- `auto_items`: `{"items":["whole_sword"],"skill_add":1}` → `{"items":["whole_sword"]}`

### §760
- `ring_pass`: (absent) → `[985,590]`

### §768
- `choices`: `[{"target":808,"inventory_condition":["black_castle_key","signet"]},{"target":362}]` → `[{"target":808,"inventory_condition":["black_castle_key","signet","bear_key","all_key"]},{"target":362}]`

### §788
- `ring_pass`: (absent) → `[690,817]`

### §790
- `choices`: `[{"target":678,"inventory_condition":"crown"},{"target":1078,"post_combat":true}]` → `[{"target":678,"inventory_condition":"crown","consume_on_use":"crown"},{"target":1078,"post_combat":true}]`

### §795
- `auto_items`: (absent) → `{"items":["all_key"]}`

### §805
- `pearl`: (absent) → `{"eyes":2}`

### §835
- `choices`: `[{"target":888,"spell":"LEVITATION","spell_choice":true},{"target":1138,"inventory_condition":"pegasus_friend"}]` → `[{"target":888,"spell":"LEVITATION","spell_choice":true},{"target":1138,"inventory_condition":"pegasus_friend"},{"target":875,"inventory_condition":["black_castle_key","signet","bear_key","all_key"]}]`

### §837
- `auto_items`: (absent) → `{"lose":["candle"]}`

### §851
- `choices`: `[{"target":891,"inventory_condition":"copper_key","consume_on_use":"copper_key"},{"target":881}]` → `[{"target":891,"inventory_condition":["black_castle_key","bear_key","all_key"],"consume_on_use":{"any":["black_castle_key","bear_key","all_key"]}},{"target":881}]`

### §860
- `choices`: `[{"target":196},{"target":1034}]` → `[{"target":196,"inventory_condition":{"item":"knight_eyes","count":12},"consume_on_use":{"item":"knight_eyes","count":12}},{"target":1034}]`

### §881
- `choices`: `[{"target":921,"inventory_condition":"copper_key"},{"target":1123}]` → `[{"target":921,"inventory_condition":["black_castle_key","bear_key","all_key"]},{"target":1123}]`

### §893
- `choices`: `[{"target":1079,"inventory_condition":"gold_arrow"},{"target":980}]` → `[{"target":1079,"inventory_condition":"gold_arrow","consume_on_use":"gold_arrow"},{"target":980}]`

### §915
- `ring_pass`: (absent) → `[833]`

### §928
- `choices`: `[{"target":1103}]` → `[{"target":1103},{"target":968,"inventory_condition":["black_castle_key","bear_key","all_key"]}]`

### §942
- `ring_pass`: (absent) → `[250]`

### §962
- `choices`: `[{"target":1075}]` → `[{"target":1075},{"target":1002,"inventory_condition":["black_castle_key","bear_key","all_key"],"consume_on_use":{"any":["black_castle_key","bear_key","all_key"]}}]`

### §972
- `choices`: `[{"target":982,"inventory_condition":"candle"},{"target":34,"inventory_condition":"candlestick","consume_on_use":"candlestick"},{"target":878,"inventory_condition":"peacock_feather","consume_on_use":"peacock_feather"},{"target":897,"inventory_condition":"silver_vessel","consume_on_use":"silver_vessel"},{"target":1169,"inventory_condition":"gold_necklace","consume_on_use":"gold_necklace"},{"target":1121}]` → `[{"target":982,"inventory_condition":"candle"},{"target":34,"inventory_condition":"candlestick","consume_on_use":"candlestick"},{"target":878,"inventory_condition":"peacock_feather","consume_on_use":"peacock_feather"},{"target":897,"inventory_condition":"silver_vessel","consume_on_use":"silver_vessel"},{"target":1169,"inventory_condition":"gold_necklace","consume_on_use":"gold_necklace"},{"target":1121},{"target":982,"inventory_condition":{"all":["unlit_candle","flint"]},"inventory_missing":"candle"}]`

### §996
- `choices`: `[{"target":880},{"target":787}]` → `[{"target":880,"inventory_condition":"silver_ring","consume_on_use":"silver_ring"},{"target":787}]`

### §1000
- `choices`: `[{"target":1010,"inventory_condition":"candle"},{"target":924},{"target":726}]` → `[{"target":1010,"inventory_condition":"candle"},{"target":924},{"target":726},{"target":1010,"inventory_condition":{"all":["unlit_candle","flint"]},"inventory_missing":"candle"}]`

### §1013
- `choices`: `[{"target":1023,"inventory_condition":"candle"}]` → `[{"target":1023,"inventory_condition":"candle"},{"target":1023,"inventory_condition":{"all":["unlit_candle","flint"]},"inventory_missing":"candle"}]`

### §1057
- `choices`: `[{"target":1034}]` → `[{"target":1034},{"target":1044,"inventory_condition":"mirror_secret"}]`

### §1071
- `auto_items`: `{"items":["signet_ruby"]}` → `{"equip":{"item":"signet_ruby"}}`

### §1074
- `choices`: `[{"target":766}]` → `[{"target":766},{"target":1114,"inventory_condition":["black_castle_key","signet","bear_key","all_key"]}]`

### §1120
- `choices`: `[{"target":1044}]` → `[{"target":1044},{"target":989,"inventory_condition":"cupboard_seen"}]`

### §1150
- `ring_pass`: (absent) → `[690,817]`

### §1155
- `choices`: `[{"target":1179}]` → `[{"target":1179},{"target":1165,"inventory_condition":"candle"},{"target":1165,"inventory_condition":{"all":["unlit_candle","flint"]},"inventory_missing":"candle"}]`

### §1174
- `auto_items`: `{"stamina_sub":2,"items":["mirror_secret"]}` → `{"stamina_sub":2,"items":["mirror_secret"],"lose":[{"any":["candle","unlit_candle"]}]}`

### §1175
- `ring_pass`: (absent) → `[933]`

### §1177
- `ring_pass`: (absent) → `[246,393,725]`

### §1189
- `choices`: `[{"target":785},{"target":89},{"target":1099}]` → `[{"target":785},{"target":89},{"target":1099},{"target":434,"inventory_condition":"stone_centaur","consume_on_use":"stone_centaur"},{"target":1149,"inventory_condition":"pass"}]`

### §1212
- `choices`: `[{"target":1062},{"target":919},{"target":910}]` → `[{"target":1062,"gold_condition":2,"stake_gold":2},{"target":1062,"gold_condition":4,"stake_gold":4},{"target":1062,"gold_condition":8,"stake_gold":8},{"target":919},{"target":910}]`
- `stake_exclude`: (absent) → `["dragon_liver"]`

### §1214
- `auto_items`: `{"items":["diving_suit"],"luck_add":1}` → `{"items":["diving_suit"]}`

## src/registries/items.json

- `water_flask`: `{"legacyRu":"Фляга с водой","kind":"item"}` → `{"legacyRu":"Фляга с водой","kind":"item","slotCost":0}`
- `bear_key`: (absent) → `{"legacyRu":"Ключ медведя","kind":"item"}`
- `all_key`: (absent) → `{"legacyRu":"Ключ «Всё»","kind":"item"}`
- `unlit_candle`: (absent) → `{"legacyRu":"Незажжённая свеча","kind":"item"}`
- `knight_eyes`: (absent) → `{"legacyRu":"Глаза Зелёных рыцарей","kind":"item"}`
- `spell_reflect`: (absent) → `{"legacyRu":"Секрет обращения заклятий","kind":"flag"}`
- `merchant_dead`: (absent) → `{"legacyRu":"Торговец убит","kind":"flag"}`
