# Agent continuation contract

This repository is an independent Reterraforged Enhanced add-on, not a fork of the main mod. User requirements take precedence over convenience. Do not claim an installable mod, visual acceptance, compatibility, or successful playtest without evidence.

## Read in this order
1. README.md and docs/MOD_INVENTORY.md, then catalog/inventory.json.
2. docs/ARCHITECTURE.md and docs/DEVELOPMENT_PLAN.md.
3. docs/CHANGELOG.md and actual CI logs.
4. generate.py (NBT and legacy validation), advanced.py (geometry v2), build_library.py, viewer/.

## Mandatory development sequence
- Inventory mods and per-version registry IDs first; then audit actual configured/placed feature graphs and biome distribution; then generate 200 unique variants per reviewed tree family/palette; then replace existing worldgen features; then playtest.
- Read actual test logs. Fix causes, not symptom suppression. Preserve unknown features on failure and report every unsupported tree. Do not use blind namespace/name deletion.
- Keep Java runtime code separate from offline tools; retain upstream RTF preset replacements and sapling behavior unless intentionally and explicitly changed.
- No release until zero unresolved entries for advertised mods, 200 validated distinct geometries per family, screenshots reviewed, and Fabric/NeoForge integration and performance tests pass.
- Document every decision, changed path, command, test result (including failures), source ref, limitation, and next action in docs/CHANGELOG.md. Update coverage and status when completing batches.
- Generated geometry is reproducible from source; no thousands of binary files committed. Keep seed/version stable; changes to shape algorithm require version bump and regenerated catalogue.
- Do not copy builders' schematics or assets without permission. User reference photos describe aesthetic targets, not downloadable assets.

## Handover
Read docs/handoff/START_HERE.md and all four technical guides; generate ledgers using python -m handoff.generate_rules --catalog site/catalog.json --audit audit/feature-graph.json --out site/handoff. Proposed ecological rules are not permission to replace. Require exact runtime registry, source feature and biome approval, preserve original on gaps. No preview-only compatibility claims.
