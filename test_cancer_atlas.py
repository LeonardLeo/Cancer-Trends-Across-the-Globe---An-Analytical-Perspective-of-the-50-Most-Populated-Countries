import unittest
from cancer_atlas_data import corr,centered,moments,aggregate_means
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

    def test_small_group_means_omitted(self):
        cube={("A","x","y","z"):[1,1.,2.,3.],("A","x","y","w"):[10,50.,60.,70.]}
        values={tuple(c[:4]):c[4:] for c in aggregate_means(cube)}
        self.assertNotIn(("A","x","y","z"),values)
        self.assertEqual(values[("A","x","y","w")],[5.,6.,7.])
        self.assertAlmostEqual(values[("A","x","y","")][0],51/11)
