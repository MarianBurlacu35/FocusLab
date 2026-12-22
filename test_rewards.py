import unittest
from core import connect,load,save
from rewards import stats,CITIES
from datetime import date,timedelta
class Club(unittest.TestCase):
    def test_rewards(self):
        db=connect(':memory:')
        d,v=load(db,'personal')
        d['logs']=[dict(name='Lab',date=(date.today()-timedelta(days=i)).isoformat(),actual=60,min=50,note='',campus=city) for i,city in enumerate(CITIES)]
        d['profile']={'owned':['Mint jacket'],'coat':'Mint','campus':'Iași'}
        save(db,'personal',d,v)
        got,_=load(db,'personal')
        self.assertEqual(d,got)
        info=stats(got['logs'])
        self.assertEqual((info['coins'],info['streak'],len(info['stamps'])),(70,10,10))
        self.assertTrue(info['badges']['Grand tour'])
        self.assertFalse(load(db,'demo')[0]['logs'])
        d['profile']['owned']=['Fake']
        self.assertRaises(ValueError,save,db,'personal',d,1)
