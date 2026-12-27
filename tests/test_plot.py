import unittest
import tempfile
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import manuscriptplots as p

class PlotTest(unittest.TestCase):
    def tearDown(self): plt.close("all")
    def test_style_and_restore(self):
        old=matplotlib.rcParams["font.size"]
        with p.style(font_size=9) as font:
            self.assertTrue(font)
            self.assertEqual(matplotlib.rcParams["font.size"],9)
        self.assertEqual(matplotlib.rcParams["font.size"],old)
    def test_sizes(self):
        self.assertEqual(p.figure_size("double",height=2),(7.16,2))
        with self.assertRaises(ValueError): p.figure_size("bad")
    def test_lines_and_bars(self):
        with p.style():
            f,a=p.subplots()
            self.assertEqual(len(p.line_series(a,[1,2],{"a":[2,3],"b":[3,4]})),2)
            with self.assertRaises(ValueError): p.line_series(a,[1,2],{"a":[1]})
            f,a=p.subplots()
            b=p.grouped_bars(a,["A","B"],{"a":[1,2],"b":[3,4]},annotate=True)
            self.assertEqual(len(b),2)
            self.assertNotEqual(b[0][0].get_hatch(),b[1][0].get_hatch())
    def test_learning_and_heatmap(self):
        with p.style():
            f,ax=p.learning_curves([1,2,3],[.46,.35,.30],[.94,.95,.96])
            self.assertEqual(len(ax),2)
            f,a=p.subplots()
            p.heatmap(a,[[1,2],[3,4]],fmt=".0f")
            self.assertEqual(len(a.texts),4)
    def test_band(self):
        f,a=p.subplots()
        p.confidence_band(a,[0,1],[0,0],[1,1])
        with self.assertRaises(ValueError): p.confidence_band(a,[0,1],[2,2],[1,1])
    def test_exports(self):
        with tempfile.TemporaryDirectory() as d, p.style():
            f,a=p.subplots(); a.plot([1,2],[3,4])
            paths=p.save(f,Path(d)/"test",formats=("pdf","png","svg"))
            self.assertEqual(len(paths),3)
            self.assertEqual(paths[0].read_bytes()[:4],b"%PDF")
            self.assertEqual(paths[1].read_bytes()[:8],b"\x89PNG\r\n\x1a\n")
            self.assertIn(b"<svg",paths[2].read_bytes())
            with self.assertRaises(FileExistsError): p.save(f,Path(d)/"test")

if __name__ == "__main__": unittest.main()
