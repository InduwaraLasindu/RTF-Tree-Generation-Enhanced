# Builder-inspired uncommon trees

References (techniques only; no copied structures/assets):
- https://chunkshift.com/2024/05/14/i-built-a-custom-tree-house-in-minecraft/ — walls, fences and gates taper branches; stripped wood and mixed palettes break up trunk texture.
- https://blocklab.tools/guides/how-to-make-custom-trees-in-minecraft — trunk taper, branch hierarchy, smaller fence/wall shapes and layered foliage.
- https://www.reddit.com/r/Minecraftbuilds/comments/1vy4kop/custom_trees_and_foliage/ — fences/gates, stairs/slabs/trapdoors for fine limbs; leaf shading.
- https://www.reddit.com/r/DetailCraft/comments/1osxe5n — trunk detailing and small branch materials.

Implementation: sparse additions only; full logs remain intact for foliage distance. Exact source-inventoried matching wood fence, gate, trapdoor, stairs, slab and button IDs; unavailable materials omitted. Occasional colored pane strands in selected crown styles, not ordinary natural forest trees. WebGL uses partial geometry, not full cubes; glass is cutout-tinted approximation, not true blended transparency. Connection states and support constraints checked offline, actual Minecraft updates and trapdoor orientation require runtime visual testing.

Rarity: 4% of eligible Random Tree picks; manual selection always available. Proposed runtime defaults 3.5% of eligible trees, max 2.5% overall, 2 per 16-chunk region, 24 special blocks per tree. These are configurable design targets, not measured performance nor integrated worldgen spawn rates. No block entities or powered blocks. Implement deterministic region caps in runtime and profile real chunk generation / client frame times before enabling in releases.
