<div align="center">

<a href="https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/"><img src="https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/media/hero.png" alt="Forests, reimagined — actual generated tree renders" width="100%"></a>

# RTF Tree Generation Enhanced

**A procedural tree library and forest-generation research project for Reterraforged Enhanced.**

[![Tree Explorer](https://img.shields.io/badge/3D_TREE_EXPLORER-OPEN-8fbb70?style=for-the-badge)](https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/)
[![Developer handover](https://img.shields.io/badge/DEVELOPER_HANDOVER-READ-36543b?style=for-the-badge)](docs/handoff/START_HERE.md)
[![Catalogue CI](https://github.com/InduwaraLasindu/RTF-Tree-Generation-Enhanced/actions/workflows/catalogue.yml/badge.svg)](https://github.com/InduwaraLasindu/RTF-Tree-Generation-Enhanced/actions/workflows/catalogue.yml)

2,600 base geometries · 13 morphologies · 86 inventoried log types · 6 decoration styles

</div>

> **Development status:** working library and viewer prototypes, not an installable Minecraft mod. Runtime replacement, species-specific artistic refinement, biome approvals and in-game testing remain required.

## The collection

<a href="https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/#featured"><img src="https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/media/gallery.png" alt="Six actual generated tree models: oak, cherry, spruce, willow, jungle and maple" width="100%"></a>

Real generated block geometry rendered by the explorer's WebGL renderer, **not Minecraft gameplay screenshots**. Original preview textures are used; import your own Minecraft or mod JAR textures in the viewer.

## Explore in 3D

Visit the [Tree Explorer](https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/) to select a mod, material, biome evidence, morphology, growth stage and variant. Rotate, zoom, isolate foliage and accents, change decoration styles, save favorites, share direct tree links, export voxel JSON and capture PNGs. Random Tree samples the entire catalogue. GitHub Actions regenerates both the showcase and website from actual geometry.

## Design principles

| Tree library | Forest ecosystem | Runtime integration |
| :-- | :-- | :-- |
| 200 distinct base geometries per morphology | Native climate, soil and water | Replace, don't duplicate existing trees |
| Branching, roots, foliage and bark variation | Mixed ages, gaps, native understory | Preserve selectors and placement |
| Vines, moss, frost, uncommon builder accents | Biome-specific density proposals | Registry approval and native fallback |

Target: at least 200 distinct species-specific designs per supported family. Shared morphology is a foundation, not finished species-specific art. Builder rarity and budgets are proposals for runtime, not measured spawn rates.

## Mod coverage

| Mod | Inventory status |
| :-- | :-- |
| Minecraft Java 1.21.1 | Baseline |
| Biomes O' Plenty | Source inventory and feature audit |
| Oh The Biomes We've Gone | Source inventory and feature audit |
| Regions Unexplored | Source inventory and feature audit |
| Nature's Spirit | Source inventory and feature audit |

[Complete mod inventory](docs/MOD_INVENTORY.md) · [Exact material IDs](catalog/inventory.json). Source-level coverage does not establish runtime compatibility.

## Developer handover

**Start with [the integration guide](docs/handoff/START_HERE.md).** The receiving [Reterraforged Enhanced](https://github.com/InduwaraLasindu/reterraforged-enhanced) team can implement an optional built-in feature or add-on.

| Resource | Contents |
| :-- | :-- |
| [Runtime integration](docs/handoff/RUNTIME_INTEGRATION.md) | Java hooks, ownership and placement |
| [Placement & ecology](docs/handoff/PLACEMENT_AND_ECOLOGY.md) | Biome and native vegetation rules |
| [Materials & export](docs/handoff/MATERIALS_AND_EXPORT.md) | Semantic roles, palette compiler and NBT |
| [Testing & release](docs/handoff/TEST_AND_RELEASE.md) | Game tests, performance and gates |
| [All log rules](handoff/log_inventory_rules.json) | Individual log design specifications |
| [Worldgen policy](handoff/worldgen_policy.json) | Proposed ecology parameters |
| [Existing RTF routes](handoff/rtf_existing_routes.json) | Source-verified vanilla replacement routes |
| [Generated ledgers](https://induwaralasindu.github.io/RTF-Tree-Generation-Enhanced/handoff/) | Per-profile, biome and feature review |
| [AI developer instructions](AGENTS.md) | Continuation contract |

## Reproduce locally

Python 3.12, standard library only for geometry:

```bash
python -m unittest discover -s tests -v
python build_library.py --out site
python -m http.server 8000 --directory site
```

Open http://localhost:8000. For source associations, run the pinned source audit first and pass `--audit audit/feature-graph.json`. See the handover for full commands. To generate showcase media, install Playwright and Chromium as in catalogue.yml and run node tests/render_showcase.cjs. Generator-only builds do not include the generated PNGs.

[Architecture](docs/ARCHITECTURE.md) · [Development plan](docs/DEVELOPMENT_PLAN.md) · [Builder techniques](docs/BUILDER_TECHNIQUES.md) · [Engineering log](docs/CHANGELOG.md)

<div align="center"><sub>Built to explore better forests, one block at a time.</sub></div>
