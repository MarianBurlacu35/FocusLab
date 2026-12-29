import unittest,sqlite3
from core import connect,load,save
from xp import progress,threshold,points
class XP(unittest.TestCase):
    def test_levels(self):
        for i in range(1,101):
            self.assertEqual(progress(threshold(i))[0],i)
            if i>1:self.assertEqual(progress(threshold(i)-1)[0],i-1)
        self.assertEqual(progress(999999),(100,1.,0))
    def test_edit(self):
        db=connect(':memory:')
        d,v=load(db,'personal')
        d['logs']=[dict(name='Test',min=50,actual=45,date='2026-12-22',grade=9,correct=8,tested=10)]
        for i,g in enumerate([9,10,10]):
            d['logs'][0]['grade']=g
            save(db,'personal',d,i)
            d,v=load(db,'personal')
            self.assertEqual(sum(sum(points(x).values()) for x in d['logs']),81+g*5)
        self.assertRaises(ValueError,points,dict(actual=5,correct=11,tested=10))
