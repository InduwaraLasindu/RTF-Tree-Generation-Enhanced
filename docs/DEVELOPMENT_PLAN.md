# Development plan and acceptance gates

| Batch | Scope | Evidence required | Status |
|---|---|---|---|
| 00 | Mod/version/material inventory | Pinned source and runtime block registry dumps | Four priority mods source-scanned; more queued |
| 01 | Geometry v2 and viewer | 200 distinct variants per morphology, NBT validation, review samples | Implementation committed, CI and visual review pending |
| 02 | Exact species and biome association | Original feature graph, provider properties, special semantics, all unmatched IDs tracked | Pending |
| 03 | Palette compiler | Registry-backed state validation, 200 NBT exports per approved profile, no unsupported blocks | Pending |
| 04 | Worldgen replacement | Old vs new feature census, no double generation, preserve saplings/non-tree features | Pending |
| 05 | Ecosystem runtime | Seed-stable across chunk orders, terrain-aware spacing, biome transitions, snow/roots/deadwood | Pending |
| 06 | Java mod packaging | Fabric and NeoForge 1.21.1 build, RTF dependency versions, optional mods | Pending |
| 07 | Playtest | Real screenshots, logs, world seeds, profiler comparisons, multi-mod and absent-mod combinations | Pending |
| 08 | Expand inventory and port | Same gates per mod and Minecraft version; no blanket compatibility claim | Pending |

## Visual acceptance
Use the user's original reference builds for block-level quality and real forest reference for stand structure. Review 8 growth classes per family at multiple angles. Check tapered branching, organic curvature, irregular layered crown, distinct species silhouettes, natural trunk ratios and no obvious repeated blobs. Require user review before declaring artwork accepted. Preview viewer must let users select every profile and every variant, hide foliage and inspect dimensions. Later add actual texture rendering, palette accents, forest preview, seed controls and in-game camera captures.

## CI
Run python -m unittest discover -s tests -v, then python build_library.py --out site. Full catalogue build checks 200 unique rotation/reflection signatures per shape and NBT round-trip. Inspect action logs and fix any failed variant. Pages requires repository Settings > Pages > GitHub Actions and a successful main branch deployment; feature branches publish a downloadable artifact only. Current viewer is simplified, not Minecraft screenshots.
