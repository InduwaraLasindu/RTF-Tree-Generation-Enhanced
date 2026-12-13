import unittest
from catalog.derive_profiles import derive
class Profiles(unittest.TestCase):
    def test_cross_namespace_and_alternate_foliage(self):
        t={"id":"demo:apple_tree","type":"minecraft:tree","biomes":["demo:orchard"],"materials":[
            {"id":"minecraft:oak_log","path":"$.trunk_provider.state"},
            {"id":"minecraft:oak_leaves","path":"$.foliage_provider.entries[0].data"},
            {"id":"demo:apple_leaves","path":"$.foliage_provider.entries[1].data"}]}
        p,m=derive({"terminals":[t]})
        self.assertFalse(m);self.assertEqual(len(p),2)
        self.assertTrue(all(x["owner"]=="demo" and x["log"]=="minecraft:oak_log" and x["provider_mixture"] for x in p))
    def test_mixed_logs_remain_unapproved(self):
        t={"id":"demo:mixed","type":"minecraft:tree","materials":[
            {"id":"demo:a_log","path":"$.trunk_provider.entries[0].data"},
            {"id":"demo:b_log","path":"$.trunk_provider.entries[1].data"},
            {"id":"demo:a_leaves","path":"$.foliage_provider.state"}]}
        p,m=derive({"terminals":[t]});self.assertFalse(p);self.assertEqual(len(m),1)
