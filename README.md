# RTF Tree Generation Enhanced

Independent tree and forest world-generation add-on for [Reterraforged Enhanced](https://github.com/InduwaraLasindu/reterraforged-enhanced). **Development prototype, not an installable Minecraft mod yet.**

Goal: replace every supported vanilla/modded world-generated tree with at least 200 distinct, high-quality variants per natural tree family, preserving species identity and biome ecology. Real forests determine density and placement; detailed Minecraft reference builds determine aesthetic quality.

## Start here
- [Mod and material inventory](docs/MOD_INVENTORY.md) and [machine-readable catalogue](catalog/inventory.json)
- [Architecture](docs/ARCHITECTURE.md)
- [Development plan](docs/DEVELOPMENT_PLAN.md)
- [Engineering log](docs/CHANGELOG.md)
- [Agent handoff](AGENTS.md)

## Preview
A static voxel viewer is built by CI. Download the tree-catalogue-3d artifact from [Actions](../../actions), extract it, and serve its directory with python -m http.server 8000, then open http://localhost:8000. The public viewer is deployed at https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/ (first successful deployment: run 49121868820). Choose mod, material profile, morphology, growth stage and variant; rotate, zoom, toggle foliage, or press Random Tree to sample across the entire catalogue. The WebGL2 viewer draws textured cubes using the actual generated voxels, with depth buffering, oriented bark/end grain and cutout leaf textures. Original pixel-art textures are included; import your own Minecraft client JAR, mod JARs or resource-pack ZIP/extracted folder for matching source textures (processed locally, never uploaded). Custom model/tint mapping is not yet complete. The explorer includes search, saved selections on this device, shareable tree links, PNG snapshots, semantic voxel JSON export, touch zoom and source evidence.

## Develop locally
Python 3.12, no third-party packages needed:
    python -m unittest discover -s tests -v
    python build_library.py --out site
    python -m http.server 8000 --directory site

Generated geometry is not committed. The catalogue holds semantic voxel roles; material previews use source-inventoried candidate IDs, not validated runtime replacements. Current status: inventory and geometry/viewer source implementation; runtime add-on, mod registry validation, complete tree feature replacement, forest ecology and game playtests remain pending. Do not install as a finished mod.

### Source biome evidence
The catalogue workflow runs the pinned feature-graph audit before generating the website. The viewer includes observed source log/foliage provider combinations and filters by source biome, reports unpaired foliage, and distinguishes mixed-provider previews from verified replacements. To reproduce locally, run the auditor against the pinned source roots or installed jars and pass `--audit audit/feature-graph.json` to `build_library.py`. The published inventory and audit remain incomplete until a runtime registry dump is supplied.

## Developer handover
Start with [handover guide](docs/handoff/START_HERE.md), [runtime integration](docs/handoff/RUNTIME_INTEGRATION.md), [placement and ecology](docs/handoff/PLACEMENT_AND_ECOLOGY.md), [materials and export](docs/handoff/MATERIALS_AND_EXPORT.md), [test/release checklist](docs/handoff/TEST_AND_RELEASE.md). [Worldgen policy](handoff/worldgen_policy.json) and [all log rules](handoff/log_inventory_rules.json) are checked in. Every catalogue build generates per-profile, biome and terminal review ledgers at https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/handoff/ . All candidates blocked until runtime approval. Receiving repository unchanged.
