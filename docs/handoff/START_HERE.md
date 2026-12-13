# Handover to the Reterraforged Enhanced developers

## Objective and baseline
Integrate the tree library as an optional built-in RTF Enhanced feature (recommended because its template machinery already exists) or independent loader-compatible add-on. Replace original world-generated trees; never add a competing duplicate layer. Preserve every original species and biome's native placement behavior. The final goal is 200 genuinely distinct, species-specific designs per supported family, not just recolors. Current foundation: 13 shared morphologies, 200 geometries each; six decorative styles, source-inventoried materials, textured web preview. Not an installable mod and not yet visually accepted or game-tested.

- Receiving source inspected: https://github.com/InduwaraLasindu/reterraforged-enhanced/tree/f724ac574c2d192dbb3cfb601f20b083ba9f0f91 (Minecraft Java 1.21.1, RTF 0.0.37, Fabric and NeoForge). Recheck HEAD and version before integration.
- Library source: https://github.com/InduwaraLasindu/RTF-Tree-Generation-Enhanced (baseline 3408e5e27b65f5b6038191e3295c7a6427756d77 plus this handover).
- Previous confirmed main build: 49125598637 success. Preview: https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/
- Receiving repository not modified in this handover.

## Read in order
1. START_HERE.md, RUNTIME_INTEGRATION.md, PLACEMENT_AND_ECOLOGY.md, MATERIALS_AND_EXPORT.md, TEST_AND_RELEASE.md.
2. handoff/worldgen_policy.json: proposed species designs, numerical ecology calibration and object placement rules. handoff/log_inventory_rules.json: every inventoried log (86) and special material queue; exact materials in catalog/inventory.json.
3. Generated tree_rules.json, tree_rules.csv and TREE_RULES.md: each catalogue material profile, geometry indices by size, original source evidence, candidate ecology and special requirements. biome_rules.json: inverse exact source biome index and object rules. feature_review.json: every scanned candidate terminal, paths, uncovered references, unresolved leaves/logs and source errors. All approvals blocked until runtime validation; no fabricated biome associations for inventory-only profiles.
4. AGENTS.md, docs/ARCHITECTURE.md, docs/MOD_INVENTORY.md, docs/BUILDER_TECHNIQUES.md, catalog/rarity_policy.json, engineering log and actual test results.

## Reproduce
Python 3.12, standard library only. Check out exact upstream source commits listed in .github/workflows/audit.yml, or provide installed mod jars for audit.
    python -m unittest discover -s tests -v
    python -m catalog.audit_features <source-root-or-jar> ... --out audit/feature-graph.json
    python build_library.py --out site --audit audit/feature-graph.json
    python -m handoff.generate_rules --catalog site/catalog.json --audit audit/feature-graph.json --out site/handoff
The catalogue workflow regenerates and publishes ledgers to site/handoff/ with the same geometry build. Public entry: https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/handoff/ . Source audit alone misses vanilla runtime registries, optional overlays, code-registered and unsupported custom feature types. Never interpret its output as a whitelist.

## Work in gated batches
A. Integrate existing RTF vanilla template pools with same placement, size and sapling semantics.
B. Runtime registry/feature dump and exact per-biome adapters for ordinary modded tree features.
C. Special adapters for wetland, fungi, roots, fruits, weighted foliage, code-defined and structure trees.
D. Optional ecology coordinator and native understory/deadwood changes, measured against baseline.
E. Builder accents, bounded update/cache budget, actual screenshot review, performance and compatibility tests.
F. Expand every species-specific geometry and more mods/version branches. Keep feature disabled by default until gates pass. Preserve original on missing evidence.

The exact existing RTF vanilla routes and grass/flower routes are checked in as handoff/rtf_existing_routes.json. The generated biome ledger records native vegetation roots for every scanned source biome, including non-tree roots and unmatched trees.
