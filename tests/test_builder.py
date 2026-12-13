import unittest
from advanced import variant,SHAPES,LOG,LEAF
from decorations import decorate,resolve
from builder_details import MAX_DETAILS,validate
class BuilderTests(unittest.TestCase):
    def test_all_families(self):
        for shape in SHAPES:
            for i in (0,55,105,170,190):
                tier,b=variant(shape,i)
                patch=decorate(b,shape,i,tier,"builder")
                self.assertEqual(patch,decorate(b,shape,i,tier,"builder"))
                extra=[patch[j] for j in range(3,len(patch),5) if patch[j]>=12]
                self.assertLessEqual(len(extra),MAX_DETAILS)
                if tier=="bush":self.assertFalse(extra)
    def test_actual_blocks_and_trunk_preserved(self):
        tier,b=variant("willow",170);patch=decorate(b,"willow",170,tier,"builder")
        p={"log":LOG,"leaf":LEAF,"builder_materials":{k:"minecraft:oak_"+k for k in ("fence","trapdoor","stairs","slab","button","fence_gate")}}
        out=resolve(b,patch,p)
        self.assertTrue(any(s[0]=="minecraft:oak_fence" for s in out.values()))
        self.assertTrue(all(p in out for p in b))
