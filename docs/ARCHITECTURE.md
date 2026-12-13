# Architecture and integration contract

## Pipeline
Versioned mod inventory -> configured/placed feature graph audit -> species/palette/biome mapping -> shared semantic voxel geometry -> compiler to Java NBT -> RTF runtime replacement -> ecosystem placement -> in-game validation.

Geometry uses log axis, leaf distance and coordinates as semantic roles. A material profile resolves these to registered BlockState values. Same-name source pairs are **candidates**, not actual feature-provider evidence. Include alternate foliage, bark, fruits, moss, roots, vine support, snow, deadwood and native tree decorators. Preserve special biome rules. Future palette compiler must validate property existence/value against runtime registries, preserve functional leaves and ensure mod wood participates in leaf distance tags. No silent fallback to air or oak.

## Geometry constraints
200 variants per morphology, with uniqueness under rotations/reflections. Distinct age/size classes; rare old growth; branch forks; asymmetry; conifer whorls; willow curtains; savanna umbrellas; mangrove roots; palm fronds; baobab trunk; dead and fallen trees. Current v2 is procedural preview, not visually approved. Shape max horizontal offset 15 blocks, vertical 40; anchor at bottom log. RTF TemplateRegion limits placements to the surrounding 3x3 chunks, and FeatureTemplate.relativize shifts origin to the lowest occluding block. Validate after re-anchoring and all rotations. Wider trees require upstream region-aware algorithm, not silently clipped structures.

## Runtime replacement (not yet implemented)
Target first Minecraft 1.21.1 main branch of InduwaraLasindu/reterraforged-enhanced. Audit PresetBiomeModifierData, PresetTemplatePaths, TemplateFeature, FeatureTemplateManager, TreePlacement and the loader-specific ReplaceModifier. RTF uses explicit structures/... .nbt resource paths and a template feature with templates/placement/paste/decorator. Do not confuse Java structures paths with vanilla 1.21 data pack structure convention; follow RTF's custom resource lookup. Version branches need adapters.
- Discover final biome generation lists after other mods and RTF adjustments. Use exact holder identities, traverse configured/placed feature selectors recursively, preserve non-tree leaves and wrapper weights. Prefer new generated tree configured IDs and per-biome placed wrappers rather than overriding global configured IDs (saplings can reference originals).
- Support vanilla tree, BOP custom features, structure-backed and code-backed mod trees with explicit adapters. Resolve tags, inline holders, weighted providers, random selectors; reject cycles and unknown graph types. Missing blocks or unsupported decorators must retain original feature and report incomplete coverage.
- Ensure a single ownership policy for every tree-producing terminal per biome; deduplicate when existing RTF replacement already owns it. Dynamic Trees requires an exclusive ownership choice. Do not add a second tree layer. Preserve flowers, giant mushrooms, shrubs, fruit and non-tree branches unless deliberately replaced by ecological rules.
- Native Fabric and NeoForge registration and loader test separately. Do not enable a replacement until successful round-trip registry lookup, original-versus-replacement feature census, and chunk generation logs. Existing chunks are not retroactively rewritten.

## Forest ecosystem
Use deterministic world-coordinate climate, moisture, fertility, slope, altitude, biome edge and disturbance fields, not independent random rolls per chunk. Form coherent stands, gaps and regeneration patches. Match original species weights/biome tolerances, use separate canopy/understory/deadwood budgets. Sample globally stable candidates with fixed neighbor halo and deterministic priority conflict resolution; terrain suitability and actual footprint occupancy before commit. Avoid chunk loading outside generation bounds; seed from world seed, stable position, profile and version. Never use global mutable RNG.
- Tropical: closed multilayer canopy, gaps with regeneration, buttress roots, vines, moss, humidity-linked mushrooms.
- Temperate: mixed age stands, denser patches, gaps, ferns, flowers on edges, coarse woody debris and fungal patches around it.
- Boreal: conifer stands, narrower canopy, snow based on exposed support, sparse understory where shaded.
- Savanna: open grass and clusters of drought-tolerant flat-crowned trees; no rainforest density.
- Riparian/swamp: water-tolerant species, flood height, soil-specific root adapters; avoid unsupported water placements.
- Alpine/desert: sparse stunted, wind-shaped plants; avoid trees beyond treeline and steep unsupported slopes.
- Fungi/flowers: moisture, shade, soil and deadwood dependencies; do not generate every feature everywhere. Retain mod-specific ecology.
Reference: https://extension.psu.edu/managing-forests-for-both-wildlife-and-carbon-why-forest-structure-matters (horizontal gaps, dense patches, vertical canopy/understory, deadwood). Numeric densities and tolerances need playtest calibration, not invented universal forest constants.
