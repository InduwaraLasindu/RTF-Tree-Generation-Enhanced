# Mod and tree-material inventory

Phase 0: inventory before geometry. Source trees are pinned below; this is not a runtime compatibility claim. The complete machine-readable inventory also includes biome, configured feature and placed feature resource names when present in source assets.

| Mod | Logs | Wood | Leaves | Biome JSONs | Configured features | Placed features |
|---|---:|---:|---:|---:|---:|---:|
| Minecraft Java | 8 | 8 | 10 | 0 | 0 | 0 |
| Biomes O' Plenty | 13 | 13 | 22 | 69 | 279 | 321 |
| Oh The Biomes We've Gone | 25 | 28 | 60 | 55 | 499 | 168 |
| Regions Unexplored | 23 | 20 | 33 | 71 | 307 | 343 |
| Nature's Spirit | 17 | 16 | 30 | 69 | 177 | 232 |

## Minecraft Java

Vanilla baseline, not a registry dump.

- Logs: oak_log, spruce_log, birch_log, jungle_log, acacia_log, dark_oak_log, mangrove_log, cherry_log
- Wood: oak_wood, spruce_wood, birch_wood, jungle_wood, acacia_wood, dark_oak_wood, mangrove_wood, cherry_wood
- Leaves: oak_leaves, spruce_leaves, birch_leaves, jungle_leaves, acacia_leaves, dark_oak_leaves, mangrove_leaves, cherry_leaves, azalea_leaves, flowering_azalea_leaves
- Special materials requiring classification: crimson_stem, warped_stem, crimson_hyphae, warped_hyphae, bamboo_block, mangrove_roots, muddy_mangrove_roots
- Stripped variants: not recorded
- Later versions: pale_oak_log, pale_oak_wood, pale_oak_leaves

## Biomes O' Plenty

Source: https://github.com/Glitchfiend/BiomesOPlenty/tree/1.21.1 · commit `32ec5f0a17c2101802fc0458f3c6ea85052f70fb`, tree `49962c0de89f1d70efc6c061f620a73a06623465`.

- Logs: dead_log, empyreal_log, fir_log, hellbark_log, jacaranda_log, magic_log, mahogany_log, maple_log, palm_log, pine_log, redwood_log, umbran_log, willow_log
- Wood: dead_wood, empyreal_wood, fir_wood, hellbark_wood, jacaranda_wood, magic_wood, mahogany_wood, maple_wood, palm_wood, pine_wood, redwood_wood, umbran_wood, willow_wood
- Leaves: bramble_leaves, cypress_leaves, dead_leaves, empyreal_leaves, fir_leaves, flowering_oak_leaves, hellbark_leaves, jacaranda_leaves, magic_leaves, mahogany_leaves, null_leaves, orange_maple_leaves, origin_leaves, palm_leaves, pine_leaves, rainbow_birch_leaves, red_maple_leaves, redwood_leaves, snowblossom_leaves, umbran_leaves, willow_leaves, yellow_maple_leaves
- Special materials requiring classification: none found
- Stripped variants: stripped_dead_log, stripped_dead_wood, stripped_empyreal_log, stripped_empyreal_wood, stripped_fir_log, stripped_fir_wood, stripped_hellbark_log, stripped_hellbark_wood, stripped_jacaranda_log, stripped_jacaranda_wood, stripped_magic_log, stripped_magic_wood, stripped_mahogany_log, stripped_mahogany_wood, stripped_maple_log, stripped_maple_wood, stripped_palm_log, stripped_palm_wood, stripped_pine_log, stripped_pine_wood, stripped_redwood_log, stripped_redwood_wood, stripped_umbran_log, stripped_umbran_wood, stripped_willow_log, stripped_willow_wood

## Oh The Biomes We've Gone

Source: https://github.com/Potion-Studios/Oh-The-Biomes-Weve-Gone/tree/1.21.1 · commit `c630f285878efbeab4a3f046911711514c95f8be`, tree `f605f6461d7ce45117c605f678204ef562f5017e`.

- Logs: aspen_log, baobab_log, blue_enchanted_log, cika_log, cypress_log, ebony_log, fir_log, green_enchanted_log, holly_log, ironwood_log, jacaranda_log, mahogany_log, maple_log, palm_log, palo_verde_log, pine_log, rainbow_eucalyptus_log, redwood_log, sakura_log, skyris_log, spirit_log, white_mangrove_log, willow_log, witch_hazel_log, zelkova_log
- Wood: aspen_wood, baobab_wood, blue_enchanted_wood, cika_wood, cypress_wood, ebony_wood, fir_wood, florus_wood, green_enchanted_wood, holly_wood, imbued_blue_enchanted_wood, imbued_green_enchanted_wood, ironwood_wood, jacaranda_wood, mahogany_wood, maple_wood, palm_wood, palo_verde_wood, pine_wood, rainbow_eucalyptus_wood, redwood_wood, sakura_wood, skyris_wood, spirit_wood, white_mangrove_wood, willow_wood, witch_hazel_wood, zelkova_wood
- Leaves: araucaria_leaves, aspen_leaves, baobab_leaves, blooming_witch_hazel_leaves, blue_enchanted_leaves, blue_spruce_leaves, brown_birch_leaves, brown_oak_leaves, brown_zelkova_leaves, cika_leaves, cypress_leaves, ebony_leaves, fir_leaves, firecracker_leaves, flowering_baobab_leaves, flowering_indigo_jacaranda_leaves, flowering_ironwood_leaves, flowering_jacaranda_leaves, flowering_orchard_leaves, flowering_palo_verde_leaves, flowering_skyris_leaves, flowering_spirit_leaves, flowering_yucca_leaves, green_apple_skyris_leaves, green_enchanted_leaves, holly_berry_leaves, holly_leaves, indigo_jacaranda_leaves, ironwood_leaves, jacaranda_leaves, mahogany_leaves, maple_leaves, orange_birch_leaves, orange_oak_leaves, orange_spruce_leaves, orchard_leaves, palm_leaves, palo_verde_leaves, pine_leaves, rainbow_eucalyptus_leaves, red_birch_leaves, red_maple_leaves, red_oak_leaves, red_spruce_leaves, redwood_leaves, ripe_baobab_leaves, ripe_orchard_leaves, ripe_yucca_leaves, silver_maple_leaves, skyris_leaves, spirit_leaves, white_mangrove_leaves, white_sakura_leaves, willow_leaves, witch_hazel_leaves, yellow_birch_leaves, yellow_sakura_leaves, yellow_spruce_leaves, yucca_leaves, zelkova_leaves
- Special materials requiring classification: attached_pale_pumpkin_stem, brown_mushroom_stem, florus_stem, pale_pumpkin_stem, spirit_roots, white_mushroom_stem
- Stripped variants: stripped_aspen_log, stripped_aspen_wood, stripped_baobab_log, stripped_baobab_wood, stripped_blue_enchanted_log, stripped_blue_enchanted_wood, stripped_cika_log, stripped_cika_wood, stripped_cypress_log, stripped_cypress_wood, stripped_ebony_log, stripped_ebony_wood, stripped_fir_log, stripped_fir_wood, stripped_florus_stem, stripped_florus_wood, stripped_green_enchanted_log, stripped_green_enchanted_wood, stripped_holly_log, stripped_holly_wood, stripped_ironwood_log, stripped_ironwood_wood, stripped_jacaranda_log, stripped_jacaranda_wood, stripped_mahogany_log, stripped_mahogany_wood, stripped_maple_log, stripped_maple_wood, stripped_palm_log, stripped_palm_wood, stripped_palo_verde_log, stripped_palo_verde_wood, stripped_pine_log, stripped_pine_wood, stripped_rainbow_eucalyptus_log, stripped_rainbow_eucalyptus_wood, stripped_redwood_log, stripped_redwood_wood, stripped_sakura_log, stripped_sakura_wood, stripped_skyris_log, stripped_skyris_wood, stripped_spirit_log, stripped_spirit_wood, stripped_white_mangrove_log, stripped_white_mangrove_wood, stripped_willow_log, stripped_willow_wood, stripped_witch_hazel_log, stripped_witch_hazel_wood, stripped_zelkova_log, stripped_zelkova_wood

## Regions Unexplored

Source: https://github.com/UHQ-GAMES-MODS/REGIONS_UNEXPLORED_FORGE/tree/1.21 · commit `0e37a0301b24b5847babb32ccb222bd5365a5498`, tree `9a0db645ac79ee6bd5de6cd015574e47ff7f652f`.

- Logs: alpha_log, ashen_log, bamboo_log, baobab_log, blackwood_log, brimwood_log, cobalt_log, cypress_log, dead_log, eucalyptus_log, joshua_log, kapok_log, larch_log, magnolia_log, maple_log, mauve_log, palm_log, pine_log, redwood_log, silver_birch_log, small_oak_log, socotra_log, willow_log
- Wood: ashen_wood, baobab_wood, blackwood_wood, brimwood_wood, cobalt_wood, cypress_wood, dead_wood, eucalyptus_wood, joshua_wood, kapok_wood, larch_wood, magnolia_wood, maple_wood, mauve_wood, palm_wood, pine_wood, redwood_wood, silver_birch_wood, socotra_wood, willow_wood
- Leaves: alpha_leaves, apple_oak_leaves, ashen_leaves, bamboo_leaves, bamboo_log_leaves, baobab_leaves, blackwood_leaves, blue_magnolia_leaves, brimwood_leaves, cypress_leaves, dead_leaves, dead_pine_leaves, enchanted_birch_leaves, eucalyptus_leaves, flowering_leaves, golden_larch_leaves, joshua_leaves, kapok_leaves, larch_leaves, magnolia_leaves, maple_leaves, mauve_leaves, orange_maple_leaves, palm_leaves, pine_leaves, pink_magnolia_leaves, red_maple_leaves, redwood_leaves, silver_birch_leaves, small_oak_leaves, socotra_leaves, white_magnolia_leaves, willow_leaves
- Special materials requiring classification: blue_bioshroom_hyphae, blue_bioshroom_stem, cobalt_roots, green_bioshroom_hyphae, green_bioshroom_stem, pink_bioshroom_hyphae, pink_bioshroom_stem, yellow_bioshroom_hyphae, yellow_bioshroom_stem
- Stripped variants: stripped_bamboo_log, stripped_baobab_log, stripped_baobab_wood, stripped_blackwood_log, stripped_blackwood_wood, stripped_blue_bioshroom_hyphae, stripped_blue_bioshroom_stem, stripped_brimwood_log, stripped_brimwood_wood, stripped_cobalt_log, stripped_cobalt_wood, stripped_cypress_log, stripped_cypress_wood, stripped_dead_log, stripped_dead_wood, stripped_eucalyptus_log, stripped_eucalyptus_wood, stripped_green_bioshroom_hyphae, stripped_green_bioshroom_stem, stripped_joshua_log, stripped_joshua_wood, stripped_kapok_log, stripped_kapok_wood, stripped_larch_log, stripped_larch_wood, stripped_magnolia_log, stripped_magnolia_wood, stripped_maple_log, stripped_maple_wood, stripped_mauve_log, stripped_mauve_wood, stripped_palm_log, stripped_palm_wood, stripped_pine_log, stripped_pine_wood, stripped_pink_bioshroom_hyphae, stripped_pink_bioshroom_stem, stripped_redwood_log, stripped_redwood_wood, stripped_small_oak_log, stripped_socotra_log, stripped_socotra_wood, stripped_willow_log, stripped_willow_wood, stripped_yellow_bioshroom_hyphae, stripped_yellow_bioshroom_stem

## Nature's Spirit

Source: https://github.com/Team-Hibiscus/NaturesSpirit/tree/1.21.1 · commit `1af4e89bd7b8be0138e47cf3efde521ea491528f`, tree `a125fb7ca5c26e99cf56aeb0f464a5da57c6dfdf`.

- Logs: aspen_log, cedar_log, coconut_log, cypress_log, fir_log, ghaf_log, joshua_log, larch_log, mahogany_log, maple_log, olive_log, palo_verde_log, redwood_log, saxaul_log, sugi_log, willow_log, wisteria_log
- Wood: aspen_wood, cedar_wood, coconut_wood, cypress_wood, fir_wood, ghaf_wood, larch_wood, mahogany_wood, maple_wood, olive_wood, palo_verde_wood, redwood_wood, saxaul_wood, sugi_wood, willow_wood, wisteria_wood
- Leaves: aspen_leaves, blue_wisteria_leaves, cedar_leaves, coconut_leaves, cypress_leaves, fir_leaves, frosty_fir_leaves, frosty_redwood_leaves, ghaf_leaves, joshua_leaves, larch_leaves, mahogany_leaves, olive_leaves, orange_maple_leaves, palo_verde_leaves, part_blue_wisteria_leaves, part_pink_wisteria_leaves, part_purple_wisteria_leaves, part_white_wisteria_leaves, pink_wisteria_leaves, purple_wisteria_leaves, red_maple_leaves, redwood_leaves, saxaul_leaves, sugi_leaves, white_wisteria_leaves, willow_leaves, wisteria_leaves, yellow_aspen_leaves, yellow_maple_leaves
- Special materials requiring classification: desert_turnip_stem, lotus_stem
- Stripped variants: stripped_aspen_log, stripped_aspen_wood, stripped_cedar_log, stripped_cedar_wood, stripped_coconut_log, stripped_coconut_wood, stripped_cypress_log, stripped_cypress_wood, stripped_fir_log, stripped_fir_wood, stripped_ghaf_log, stripped_ghaf_wood, stripped_joshua_log, stripped_larch_log, stripped_larch_wood, stripped_mahogany_log, stripped_mahogany_wood, stripped_maple_log, stripped_maple_wood, stripped_olive_log, stripped_olive_wood, stripped_palo_verde_log, stripped_palo_verde_wood, stripped_redwood_log, stripped_redwood_wood, stripped_saxaul_log, stripped_saxaul_wood, stripped_sugi_log, stripped_sugi_wood, stripped_willow_log, stripped_willow_wood, stripped_wisteria_log, stripped_wisteria_wood

## Next inventory queue (unverified, not claimed supported)

- Terralith
- Geophilic
- Tectonic (terrain interoperability)
- Atmospheric
- Environmental
- Autumnity
- Windswept
- Ecologics
- Terrestria
- Traverse
- Promenade
- BloomingNature
- Meadow
- BetterEnd
- BetterNether
- The Twilight Forest
- The Aether
- Galosphere
- Dynamic Trees (exclusive ownership adapter)
- Biomes You'll Go (legacy versions only)
- Arboria
- William Wythers' Overhauled Overworld
- William Wythers' Expanded Ecosphere

## Required next audit

Resolve each configured feature to actual trunk, alternate foliage, roots, fruit, decorators and biome usage. Include vanilla-log modded trees, variants without matching log names, tag/selector references and code-registered features missing JSON. Do not enable a replacement without validated mapping. All-bark and stripped forms are palette roles; offer separate material profiles when a natural species uses them, not fictitious trees for crafting-only blocks. Special fungal/bamboo structures require distinct generators.

## Automated feature-graph audit

Run `python -m catalog.audit_features <source-root-or-jar> ... --out audit/feature-graph.json`. The audit workflow checks out the four pinned source commits, records actual configured/placed feature graphs, candidate log/leaf properties, biome associations, unresolved tags and references, and resource conflicts. The output is review evidence, not a whitelist. Runtime registry dumps and code-defined features remain required.
