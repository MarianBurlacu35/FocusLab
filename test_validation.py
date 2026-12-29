import unittest
import pandas as pd
import numpy as np
from model import ROOT,dataset,models
class Extended(unittest.TestCase):
    def test_out_of_fold(self):
        frame=pd.read_csv(ROOT/'predictions.csv')
        x,y,g=dataset()
        np.testing.assert_array_equal(frame.programme,g)
        np.testing.assert_allclose(frame.actual,y)
        np.testing.assert_allclose(frame['Previous term'],100*x[:,2])
        summary=pd.read_csv(ROOT/'validation.csv').set_index('model')
        self.assertEqual(len(set(g)),17)
        for k in models():
            e=abs(frame[k]-y)
            self.assertTrue(frame[k].between(0,100).all())
            self.assertAlmostEqual(summary.loc[k,'MAE'],e.mean())
            self.assertAlmostEqual(summary.loc[k,'RMSE'],np.sqrt((e**2).mean()))
            self.assertAlmostEqual(summary.loc[k,'macro_MAE'],e.groupby(g).mean().mean())
    def test_programme_rows(self):
        d=pd.read_csv(ROOT/'programme_metrics.csv')
        self.assertEqual(d.shape[0],85)
        self.assertFalse(d.duplicated(['model','programme']).any())
        self.assertTrue(d.groupby('model').n.sum().eq(4244).all())
