from core import *
import unittest
class Tests(unittest.TestCase):
    def test_import(self):
        db=connect(':memory:')
        d,v=load(db,'demo')
        d.update(logs=[dict(name='Test',min=40,actual=50,note='Review',date=date.today().isoformat())]*3,read=dict(answer='b',reason='control'),proposal='pilot')
        save(db,'demo',json.loads(json.dumps(d)),v)
        self.assertEqual(load(db,'demo')[0],d)
        self.assertEqual(load(db,'personal')[1],0)
        self.assertRaises(ValueError,save,db,'demo',d,v)
        self.assertRaises(ValueError,save,db,'demo',dict(d,tasks=[dict(name='',min=2,due='2027-01-01')]),1)
        self.assertEqual(load(db,'demo'),(d,1))
        self.assertEqual(factor(d['logs']),1.25)
    def test_capacity(self):
        d=dict(limit=60,tasks=[dict(name='Lab',min=100,due=date.today().isoformat())],logs=[])
        self.assertEqual(plan(d)[0]['Unscheduled'],40)
