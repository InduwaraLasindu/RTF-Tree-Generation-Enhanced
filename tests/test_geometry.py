import unittest
from advanced import TIERS, SHAPES, variant, LOG, LEAF
from generate import encode, validate
class GeometryTests(unittest.TestCase):
    def test_distribution(self):self.assertEqual(sum(t[1] for t in TIERS),200)
    def test_determinism(self):
        self.assertEqual(variant("round",100),variant("round",100))
    def test_all_shape_samples(self):
        for shape in SHAPES:
            for i in (0,20,50,85,130,165,185,195):
                with self.subTest(shape=shape,i=i):
                    _,b=variant(shape,i);validate(b,LOG,LEAF,encode(b))
if __name__=="__main__":unittest.main()
