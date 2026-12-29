import unittest
from model import split
from coach import suggestions
class Research(unittest.TestCase):
    def test_isolation(self):
        x,y,g,tr,te=split()
        self.assertFalse(set(g[tr])&set(g[te]))
        self.assertEqual(len(y),4244)
        self.assertTrue(((y>=0)&(y<=100)).all())
    def test_advice(self):
        d=dict(logs=[],tasks=[],limit=12)
        self.assertEqual(suggestions(d)[0][2],12)
        d['logs']=[dict(tested=10,correct=3,grade=5)]
        self.assertEqual(suggestions(d)[0][0],'Retry missed questions')
        self.assertIn('Review your last graded task',[i[0] for i in suggestions(d)])
