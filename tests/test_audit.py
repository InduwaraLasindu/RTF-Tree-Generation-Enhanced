import unittest
from catalog.audit_features import audit, parse_resource, load
from pathlib import Path
from tempfile import TemporaryDirectory
import json
class AuditTests(unittest.TestCase):
    def test_selector_keeps_tree_and_flower_distinct(self):
        db={"biome":{"demo:forest":{"features":[["demo:root"]]}},
            "placed_feature":{"demo:root":{"feature":"demo:selector","placement":[]},"demo:tree":{"feature":"demo:oak","placement":[]},"demo:flower":{"feature":"demo:flower","placement":[]}},
            "configured_feature":{"demo:selector":{"type":"minecraft:random_selector","config":{"features":[{"chance":0.3,"feature":"demo:flower"}],"default":"demo:tree"}},
            "demo:flower":{"type":"minecraft:flower","config":{}},"demo:oak":{"type":"minecraft:tree","config":{"trunk_provider":{"state":{"Name":"demo:oak_log","Properties":{"axis":"y"}}},"foliage_provider":{"state":{"Name":"demo:oak_leaves"}}}}}}
        sources={k:{id:{"path":id} for id in v} for k,v in db.items()}
        r=audit(db,sources)
        self.assertEqual([t["id"] for t in r["terminals"]],["demo:oak"])
        self.assertEqual(r["terminals"][0]["biomes"],["demo:forest"])
        self.assertEqual(len(r["terminals"][0]["materials"]),2)
        self.assertEqual(r["unresolved"],[])
    def test_comment_normalization_is_source_only(self):
        raw=b'{\n// source-only comment\n"value": "https://example.org"\n}'
        self.assertEqual(parse_resource(raw,True),({'value':'https://example.org'},True))
        with self.assertRaises(json.JSONDecodeError):parse_resource(raw,False)
    def test_optional_overlay_is_separate(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            a=root/'data/demo/worldgen/configured_feature/a.json'
            b=root/'resourcepacks/optional/data/demo/worldgen/configured_feature/a.json'
            for path,typ in [(a,'minecraft:tree'),(b,'minecraft:flower')]:
                path.parent.mkdir(parents=True);path.write_text(json.dumps({'type':typ}))
            db,_,conflicts,errors,notes=load([root])
            self.assertEqual(db['configured_feature']['demo:a']['type'],'minecraft:tree')
            self.assertFalse(conflicts or errors);self.assertEqual(len(notes),1)
    def test_cycles_are_reported(self):
        db={"biome":{"demo:forest":{"features":[["demo:a"]]}},
        "placed_feature":{"demo:a":{"feature":"demo:a"}},
        "configured_feature":{"demo:a":{"type":"minecraft:simple_random_selector","config":{"features":["demo:a"]}}}}
        r=audit(db,{k:{id:{} for id in v} for k,v in db.items()})
        self.assertTrue(any(x["reason"]=="cycle" for x in r["unresolved"]))
if __name__=="__main__":unittest.main()
