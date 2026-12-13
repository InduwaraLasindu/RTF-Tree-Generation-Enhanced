import unittest
from advanced import variant,SHAPES,LOG,LEAF
from decorations import decorate,resolve,STYLES,enrich_profiles
from generate import encode,decode
class DecorationTests(unittest.TestCase):
    def test_all_shapes_and_styles(self):
        for shape in SHAPES:
            for i in (0,55,105,170,190):
                tier,b=variant(shape,i)
                for style in STYLES:
                    with self.subTest(shape=shape,index=i,style=style):
                        patch=decorate(b,shape,i,tier,style)
                        self.assertEqual(patch,decorate(b,shape,i,tier,style))
                        p={"log":LOG,"leaf":LEAF,"wood":"minecraft:oak_wood","stripped":"minecraft:stripped_oak_log","alternate_leaves":["minecraft:flowering_azalea_leaves"]}
                        resolved=resolve(b,patch,p)
                        self.assertEqual(len(decode(encode(resolved))["blocks"]),len(resolved))
                        self.assertEqual(resolved[(0,0,0)][0],LOG)
                        self.assertTrue(all(v[0]!="minecraft:vine" for v in resolved.values()) if shape in {"savanna","baobab","palm","dead"} or style=="frost" else True)
    def test_vines_and_materials_are_present(self):
        tier,b=variant("tropical",170)
        patch=decorate(b,"tropical",170,tier,"lush")
        roles=set(patch[3::5]);self.assertIn(8,roles);self.assertIn(5,roles)
        self.assertEqual(decorate(b,"tropical",170,tier,"clean"),[])
    def test_no_guessed_modded_ids(self):
        p=[{"namespace":"demo","shape":"round","log":"demo:a_log","leaf":"demo:a_leaves","features":["demo:tree"]},{"namespace":"demo","shape":"round","log":"demo:a_log","leaf":"demo:b_leaves","features":["demo:tree"]}]
        enrich_profiles(p,{"mods":[{"namespace":"demo","logs":["a_log"],"wood":["a_wood"],"leaves":["a_leaves","b_leaves"]}]})
        self.assertEqual(p[0]["wood"],"demo:a_wood");self.assertIsNone(p[0]["stripped"]);self.assertEqual(p[0]["alternate_leaves"],["demo:b_leaves"])
