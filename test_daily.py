import unittest
from datetime import date
from daily import revise,check
from core import connect,load,save
class Daily(unittest.TestCase):
    def test_intervals(self):
        day=date(2026,12,22)
        card=dict(front='q',back='a',stage=0,due=day.isoformat())
        for step in (2,4,7,14,30,30):
            card=revise(card,'Remembered',day)
            self.assertEqual((date.fromisoformat(card['due'])-day).days,step)
        self.assertEqual(revise(card,'Again',day)['due'],'2026-12-23')
    def test_storage(self):
        db=connect(':memory:')
        d,v=load(db,'personal')
        d['profile']=dict(memo='Read again',goal=45,cards=[dict(front='q',back='a',stage=0,due='2026-12-22')])
        save(db,'personal',d,v)
        self.assertEqual(load(db,'personal')[0],d)
        self.assertNotIn('profile',load(db,'demo')[0])
        with self.assertRaises(ValueError):check(dict(goal=0))
