# Runtime integration specification

## Verified receiving source integration points
Source commit f724ac574c2d192dbb3cfb601f20b083ba9f0f91; paths below relative to common/src/main/java/raccoonman/reterraforged/.

| Class | Actual behavior / integration requirement |
|---|---|
| data/worldgen/preset/PresetTemplatePaths.java | Explicit structures/trees/... .nbt resource IDs. Replace pools by original family and size, not one giant pool. Check duplicate entries (pine list) as possible existing weights. |
| data/worldgen/preset/PresetConfiguredFeatures.java | RTFFeatures.TEMPLATE, inline configs, random selectors, bee decorators. Preserve selectors, native probabilities, and mushroom branches. |
| data/worldgen/preset/PresetPlacedFeatures.java | Existing placements/Poisson density; retain exact list and attempts initially. |
| data/worldgen/preset/PresetBiomeModifierData.java | Existing named vanilla VEGETAL_DECORATION replacements; vegetation_density sorts after replace names. Keep existing ownership. |
| world/worldgen/biome/modifier/VegetationDensity.java | Grass/tree/plant sliders; name classification, FastPoisson special handling. Keep category identity or update classifier, apply once. |
| world/worldgen/feature/template/TemplateFeature.java | Uniform template selection, rotation/mirror, placement, paste, biome decorator. Add weighted size/style selection only through versioned policy. growSapling separate, supports 2x2 trunk corner and bees. Preserve original sapling pool initially. |
| world/worldgen/feature/template/template/FeatureTemplate.java | Reads compressed NBT, relocates lowest occluding block, bakes rotations. Invalid palette can become air. Unchecked/checked paste may skip blocks and still return success. Explicitly validate palette and essential footprint before any mutation. |
| world/worldgen/feature/template/template/FeatureTemplateManager.java | Concurrent reload-aware cache; missing template becomes empty. Preflight resource availability, bound retained cache without breaking snapshot/reload behavior. |
| world/worldgen/feature/template/template/TemplateRegion.java | Origin chunk + surrounding 8 chunks only. No forced chunk loads, no silent clipping; validate all origins/transforms. |
| world/worldgen/feature/template/placement/TreePlacement.java | Soil and clear overhead checks, insufficient for wide footprint or water roots. Native-specific placement adapters needed. |
| world/worldgen/feature/template/paste/PasteConfig.java | base_depth, paste_air, check_bounds, replace_solid, update_post_paste. Current check_bounds selects checked paste near overground structures, NOT full footprint guard for every tree. |
| server/RTFVegetationTest.java | Existing vegetation counts, empty windows, unevenness, nearest tree, flora, chunks/s and map PNG. Extend with profile/size/style and failure diagnostics. |

Fabric .../world/worldgen/biome/modifier/fabric/ReplaceModifier.java (under fabric/src/main/java/raccoonman/reterraforged/) replaces keyed holders in selected step. NeoForge analogous neoforge/.../neoforge/ReplaceModifier.java uses AFTER_EVERYTHING. Inspect actual ordering with other mods and density, before feature sorter caches. Don't mutate frozen registries or generation settings after sorting.

## Phase A: exact existing RTF pool mapping
OAK_SMALL -> round bush/young/small; OAK_FOREST -> round small/medium; OAK_LARGE -> round large/old_growth bounded by native size. BIRCH_SMALL/FOREST/LARGE -> slender corresponding sizes; ACACIA_BUSH/SMALL/LARGE -> savanna; DARK_OAK_SMALL/LARGE -> wide, keep giant mushrooms separate; WILLOW_SMALL/LARGE -> willow using existing actual palette; PINE -> conifer, preserve variety/weights; SPRUCE_BUSH/SMALL/LARGE -> conifer; REDWOOD_LARGE/HUGE -> redwood using original RTF material (not assumed mod redwood); JUNGLE_SMALL/LARGE/HUGE -> tropical, preserve original bush/bamboo branches; MEADOW_TREE -> existing oak small pool, native bee probability 1.0. Existing native mangrove, cherry, azalea and other trees require independent exact feature audit. Do not redirect saplings or globally override source configured IDs. Do not create new additive biome feature alongside existing replaced one.

## Runtime data contract
Export effective Minecraft/loader/mod versions, pack priority, block IDs + legal property names and values, block tags, biome keys/tags/climate, configured and placed feature registry/inline holders, final ordered biome feature lists after mod contributions, all native decorator/provider configs, sapling/structure references and checksums. Source inventory is evidence, not authoritative. Reconcile actual runtime data to per-profile and per-terminal ledger. Record exact feature branch path and native placement modifiers; keep unclassified entries intact.

Implement typed adapters for vanilla tree, existing RTF template, mod-specific configured types and structure-backed trees. Recursive walker must resolve keyed and inline holders, tags, random_selector (sequential chance checks, not normalized weights), random_boolean_selector, simple_random_selector and custom types. Preserve selector order/default/weights and root placement modifiers, retain non-tree and unknown branches; detect cycles with active stack, memoize only context-safe identities. Do not replace by substring matching. Assign one owner per original tree terminal: RTF existing, approved enhanced or untouched native. Dynamic Trees and other replacement engines require exclusive ownership.

Proposed immutable compiled rule key: Minecraft/version+loader, active resource snapshot, biome ID, original feature branch path, exact native provider identity, size/placement class, profile, geometry version. Register wrapper/configs in allowed lifecycle prior to generation sorting. Use new namespaced IDs, not global replacement of configured features shared with saplings. Preserve root feature attempt count and relative species chance.

## Placement transaction (design pseudocode)
    choose original selector branch exactly once
    if disabled or no approved adapter: run original
    choose eligible size/style/template with position-derived deterministic seed
    validate template/palette, native substrate/height/water and full transformed footprint
    if invalid before writes: reject or run original once according to native policy
    commit essential logs/leaves with bounded validated writes
    place optional supported accents; skip entire unsupported chains
    apply native decorators exactly once; update bounded dirty positions
    record profile/size/style and rejection/fallback reason
Never fall back after partial mutation without rollback. Do not increase attempt density with unlimited retries. Preserve native RNG/selector semantics; document changes to random streams for new version. Keep non-tree objects, structures and protected blocks intact.

## Packaging
Recommended integrated feature flag (proposed name enhancedTreeLibrary) off by default until tests. Separate ecology and builder detail switches. External add-on is valid if it can hook the same lifecycle; version-lock RTF/MC, optional biome mods, no hard references to absent mod classes. No client-only viewer code on server. Use resource snapshot immutable cache, reload validation and namespace rtf_treepack. Never generate Python structures on chunk-generation thread. Existing chunks unchanged. Version-specific manifests, DataVersion and tests for future ports.

## Exact source route ledger
handoff/rtf_existing_routes.json contains all 20 existing tree replacement routes (including separate bamboo and river roots), exact biome whitelists, source placed-feature constants and the original RTF registration expressions including placement and available selector settings. It also records the three forest/flower ground vegetation routes. Use it as source evidence; runtime holder availability and current preset setting still decide applicability. For the full source files follow the pinned source paths. Do not substitute an ecological density estimate for those existing placement expressions.
