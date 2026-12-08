import unittest
from cancer_atlas_data import corr,centered,moments
from cancer_atlas import render

class AtlasTests(unittest.TestCase):
    def test_positive(self):
        self.assertAlmostEqual(corr(moments([{"x":1,"y":2},{"x":2,"y":4},{"x":3,"y":6}],"x","y")),1)
    def test_constant(self):
        self.assertIsNone(corr([3,3,6,3,14,6]))
    def test_centered_reversal(self):
        groups=[[{"x":1,"y":2},{"x":2,"y":1}],[{"x":10,"y":11},{"x":11,"y":10}]]
        self.assertAlmostEqual(centered([moments(g,"x","y") for g in groups]),-1)
        self.assertGreater(corr(moments(groups[0]+groups[1],"x","y")),0)
    def test_escape(self):
        self.assertIn(r"\u003c/script>",render({"x":"</script>"}))
