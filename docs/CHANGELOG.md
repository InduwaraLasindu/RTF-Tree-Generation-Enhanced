# Engineering log

## 2026-12-13 — foundation
- Existing repo initialized with README; development/treepack-foundation created.
- 113adfac: legacy deterministic voxel generator and compressed structure NBT primitives committed. Earlier local prototype is not fully imported or runtime-tested.
- 80bf6d7: inventory vanilla 1.21.1 plus source trees of BOP, BWG, Regions Unexplored and Nature's Spirit. 86 logs, 85 wood and 155 foliage names; 264 mod biome resources. Source assets do not prove actual registry/feature compatibility. Exact source refs in catalog/inventory.json.
- Geometry v2 implementation: advanced.py, build_library.py, viewer/, tests/ and catalogue CI. 200 variants requested per each of 13 morphologies, with tapered curved skeletons and connected foliage. Preview candidates derived from audited asset IDs. Unresolved log/leaf associations remain explicitly listed. No mod runtime replacement enabled.
- Documentation: AGENTS.md, architecture, plan and inventory. Pages deployment configured for main only; repository Pages activation not confirmed.
- Verification: source tree inspected via GitHub; local container cannot resolve github.com, so remote build/test must run in Actions. Do not report v2 test pass or deployment before logs confirm. No visual acceptance yet. Next: inspect CI, fix failures, add exact biome/provider audit and bring over the earlier replacement compiler with updated 200-variant contract.

## Source feature association audit
- Added catalog/audit_features.py, tests/test_audit.py and pinned-source audit Actions workflow. Detects explicit tree material provider evidence and traverses vanilla selectors, recording unresolved tags, custom features, cycles, absent references and conflicting source resources. Candidate classification never enables replacement. Corrected source commit vs tree SHA metadata. Catalogue CI sample tests passed on run 49118918324; full 2,600-geometry build was still running at inspection. Audit workflow not yet verified.

## First CI results and source-audit correction
- Catalogue run 49118918324 succeeded; all 13 morphology builds of 200 passed and the 6,275,298-byte viewer artifact (16678555608) was uploaded. Pages is disabled; no live site. Draft PR #1 opened.
- Source audit run 49119084592 failed strict JSON parsing; artifact 16677688396 retained. Counts: 1,299 configured, 1,084 placed, 296 biome JSONs, 672 candidates, 992 assignments; 12,201 unresolved (11,992 missing vanilla refs; 209 unclassified custom feature types), three source conflicts, four parse errors. Inspected actual Nature's Spirit files blooming_sugi_forest, sugi_forest, chaparral and drylands: full-line // comments. Conflicts were different optional embedded vanilla-tree resourcepacks, not one active base mod. Corrected source-only comment normalization (strict JAR parsing preserved) and excluded optional resourcepacks from default scan; added regression tests and error diagnostics. Do not treat source-only normalization as evidence of runtime validity. Need actual vanilla + installed-mod registry/pack order dump, and separate audit of each optional overlay. Re-run pending.
