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
