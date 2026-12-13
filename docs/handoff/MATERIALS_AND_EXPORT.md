# Geometry and concrete block-state compilation

generate.py: deterministic seed, Tree, NBT encode/decode and base validation. advanced.py: 13 morphologies x 200 base variants, build_shape iterator, rotation/reflection uniqueness. decorations.py: deterministic sparse natural/lush/weathered/frost/clean/builder patches, profile enrichment and concrete state resolution. builder_details.py: bounded construction details. build_library.py: semantic geometry manifest and palette associations. viewer/decorations.js: browser mirror for preview/export JSON, not a game-ready schematic.

## Schema 3, geometry 2.2-builder-details
Flat arrays of five integers [x,y,z,role,data], ground anchor (0,0,0). Base role 0/1/2 is log axis x/y/z; 3 leaf distance. Selected decorations style is a sparse replacement/addition patch, not concatenated with other styles. Roles:
4 viewer-only snow overlay (never export); 5 full bark axis; 6 stripped axis; 7 alternate leaf distance; 8 vine support (0 east,1 west,4 south,5 north); 9 moss carpet; 10 brown mushroom; 11 snow layer count; 12 fence connection mask; 13 open trapdoor direction; 14 pane connection mask; 15 slab half; 16 stair orientation; 17 wall button support-facing; 18 fence gate orientation. Builder horizontal direction list east,west,south,north (0,1,2,3), mask 1<<index. Use implementation for exact state properties. Never confuse vine and builder direction codes. Base dimensions/count not decorated dimensions/count; recompute. Material profiles use observed IDs, but modded properties not yet runtime-validated. Missing construction materials omitted; recompute connections and supports. Alternate foliage preview may not represent actual mixed provider weights.

Offline reference (not registry-validated, not release NBT):
    from advanced import build_shape
    from decorations import decorate, resolve
    from generate import encode
    index,tier,blocks,raw,dims,sig = next(build_shape("round"))
    profile={"log":"minecraft:oak_log","leaf":"minecraft:oak_leaves","wood":"minecraft:oak_wood","stripped":"minecraft:stripped_oak_log"}
    final=resolve(blocks,decorate(blocks,"round",index,tier,"natural"),profile)
    data=encode(final,version=3955)
Minecraft 1.21.1 DataVersion used by generator 3955; recheck before version port. Build concrete NBT per approved profile/installed mod set at data generation or port semantic compiler in Java; do not run Python during chunk gen. Deduplicate assets; no thousands of binary files in git. Use checksum, geometry version, profile, tier/index/style, exact registry/provider identity, actual footprint, anchor, essential vs optional roles, transformed dimensions in manifest. Suggested resource data/rtf_treepack/structures/trees/<sanitized-profile-hash>/<tier>/<index>-<style>.nbt. RTF FeatureTemplateManager uses explicit resource location rtf_treepack:structures/trees/...nbt; not vanilla 1.21 structure/ convention. Verify actual lookup.

## Strict preflight missing from current preview
Resolve all IDs against actual block registry and all properties against allowed values; no silent air/oak fallback, no unsupported block states. Verify round-trip position/palette/count, no duplicates, no air/unknown. Validate actual logs/leaves tags and leaf distance after substitutions; don't force persistent to bypass decay. Preserve waterlogged and native leaf behavior. Every optional accent must have actual support after omitted materials, transform and native placement. Vines, snow/moss, mushrooms, stair/trapdoor/button/fence/pane connections and orientation need game survival checks. Recompute dirty neighbor states only where necessary.

Check RTF relativize lowest occluding block (partial X/Z comparator): intended unique ground anchor must match actual palette occlusion. For all mirrors/rotations and every origin local coordinate 0..15, validate transformed positions inside center+8 adjacent chunks and available generation region, including negative coordinates. Bound required footprint; no clipping. Baseline paste_air=false, replace_solid=false, native bounded base_depth, check_bounds=true plus explicit footprint preflight. update_post_paste only where necessary; existing FeatureTemplate updates all recorded blocks/neighbors when enabled. Optimize dirty positions with bounded updates; verify no scheduled tick storm. Preserve native decorators once and no mutation fallback duplication.

Preview textures approximate actual artwork; direct-path imports, approximate partial models and glass. Real in-game screenshots required. Current shared shapes need further species-specific aesthetic refinement (roots, trunk taper, fine branch hierarchy, natural canopy) to match user reference quality.
