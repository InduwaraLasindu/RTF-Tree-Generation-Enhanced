import unittest,json
from pathlib import Path
from handoff.generate_rules import generate
ROOT=Path(__file__).resolve().parents[1]
class HandoffTests(unittest.TestCase):
    def test_source_paths_and_blocked_approval(self):
        policy=json.loads((ROOT/"handoff/worldgen_policy.json").read_text())
        p={"id":"demo:oak_log/oak_leaves","namespace":"demo","log":"demo:oak_log","leaf":"demo:oak_leaves","shape":"round","features":["demo:tree"]}
        a={"biome":"demo:forest","terminal":"demo:tree","step":9,"chain":["biome:demo:forest","placed_feature:demo:trees","configured_feature:demo:tree"]}
        r=generate({"geometry_version":"test","profiles":[p],"shapes":{"round":[{"index":0,"tier":"small"}]}},{"terminals":[{"id":"demo:tree","type":"minecraft:tree","materials":[]},{"id":"demo:unknown","type":"demo:tree","materials":[]}],"assignments":[a]},policy)
        self.assertEqual(r["profiles"][0]["observed_source_biomes"],["demo:forest"])
        self.assertEqual(r["biomes"]["demo:forest"][0]["source_feature_paths"],[a])
        self.assertEqual(r["profiles"][0]["approval"],"BLOCKED_PENDING_RUNTIME_REVIEW")
        self.assertEqual(len(r["terminals"]),2)
        self.assertEqual(r["terminals"][1]["profiles"],[])
    def test_inventory_only_has_no_guessed_biome(self):
        policy=json.loads((ROOT/"handoff/worldgen_policy.json").read_text())
        p={"id":"demo:missing","namespace":"demo","log":"demo:missing_log","leaf":None,"shape":"round"}
        r=generate({"geometry_version":"test","profiles":[p],"shapes":{}},{"terminals":[],"assignments":[]},policy)
        self.assertFalse(r["biomes"]);self.assertIn("unresolved foliage",r["profiles"][0]["special_requirements"])
    def test_log_coverage_and_weight_sums(self):
        inv=json.loads((ROOT/"catalog/inventory.json").read_text())
        rules=json.loads((ROOT/"handoff/log_inventory_rules.json").read_text())
        policy=json.loads((ROOT/"handoff/worldgen_policy.json").read_text())
        self.assertEqual({m["namespace"]+":"+x for m in inv["mods"] for x in m["logs"]},{x["id"] for x in rules["logs"]})
        self.assertTrue(all(not x["runtime_approved"] for x in rules["logs"]))
        for e in policy["ecologies"].values():
            if e["tier_weights"] is not None:self.assertEqual(sum(e["tier_weights"]),100)
            self.assertTrue(set(e["objects"])<=set(policy["objects"]))
