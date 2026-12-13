# Validation, performance, and release

## Existing evidence
Prior main run 49125598637 success: Python base geometry/NBT uniqueness, decoration and builder budgets, source audit, JS selection/material resolution and Chromium viewer tests. This proves offline/library behavior only, not Minecraft runtime integration, actual visual acceptance or performance.

## Runtime unit tests
- Effective registry dump and property/tag validation, optional mod absent, missing resource and reload/cache snapshots; no silent air.
- Typed graph traversal: keyed/inline holders, cycles, random_selector sequential probabilities/default, same configured ID reused by saplings, active pack overlays, unsupported custom types, mixed non-tree branches and loader modifier order; retain original exact fallback. Compare pre/post feature ordering and one owner.
- Each approved family >=200 distinct geometries, rotation/reflection duplicate checks, native palette/leaf support/root contact, all transforms and 16x16 origin positions, negative coords, height bounds, no clipping/partial writes/fallback duplication, collision and protected structures. Test native roots, fruits, vines and bee decorators.
- Rarity: deterministic region caps under several generation orders/threads, <=24 detail blocks, <=4 panes, no powered/new builder block entities, unchanged normal attempt rates. Preserve native bees.
- Saplings unchanged by default; 1x1/2x2 tests if integrated. Extend receiving PresetTemplatePathsTest and FeatureTemplateManagerTest; run actual Gradle test/build tasks, inspect logs.

## System and compatibility tests
Start with vanilla+RTF Fabric and NeoForge 1.21.1, feature disabled/enabled with identical seeds/settings. Each priority mod alone, then known-compatible combinations and realistic modpacks; absent mods, optional datapacks, reload and dedicated server. Do not force incompatible upstream mods to coexist. Every approved terminal/biome: original-vs-replacement census, correct native placement and species counts, no duplicate attempts, treeless biomes unchanged, non-tree branches preserved. All advertised families classified, known unsupported entries retained and disclosed.

Existing RTFVegetationTest, tools/servertest.sh VEGETATION=1, -Drtf.selftest=true, rtf vegetation [biome [chunks]]: recheck invocation and extend per profile/size/style, failed placement reason, native/replacement counts, builder rate. Compare trees/land, empty16/empty32, unevenness, nearest95, grass/ferns/flowers, chunks/s and map PNG. Test multiple generation orders/threads, borders, steep terrain, structures, water, snowline, negative coordinates. Compare selection/chunk hashes where native permits. Existing chunks untouched. Record seed, exact versions and commit, coordinates, profile/index/style, logs/screenshots.

Visual checks: actual game screenshots across sizes, rotations and biomes, heavy dark oak, slender birch, taper conifers, jungle layering/vines, dry spacing, willow curtains, wetland roots, palms/baobab, native fungi/fantasy and builder accents. No floating parts, decay, clipped trees, implausible canopy or unrelated materials. User's original visual quality target remains unmet by merely passing geometry validation.

## Proposed performance gates (not measured)
Identical hardware/JVM/settings/seed/mods, warmup, repeat baseline and enabled. Measure median/p95 chunk time, chunks/s, peak heap and retained cache, server tick, block updates, network/chunk size and client frame time at same render distance/settings. Initial proposed <=10% median and <=15% p95 chunk time regression; <=10% client median/p95 frame-time regression, no unbounded heap or tick growth. Tune after real measurements. Optimize by lazy bounded caches, precomputed rotation/footprint, reduced accessories/neighbor updates. Never claim rendering savings before profiling.

Release only with explicit runtime approvals and complete scope census, >=200 valid distinct species variants, visual approval, native semantics preserved, both loader tests, deterministic and performance evidence. Config rollback for new chunks only, versioned packs, migration notes, support matrix, actual CI/playtest logs, screenshots and failure history. Unknowns remain original. Keep library website and generated ledgers in sync.
