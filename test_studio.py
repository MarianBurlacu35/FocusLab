import unittest
from pathlib import Path
from reader import StudyIndex,read_pdf
from dashboard import frame
from datetime import date
class Reading(unittest.TestCase):
    def test_pdf(self):
        pages=read_pdf(Path(__file__).with_name('practice.pdf').read_bytes())
        idx=StudyIndex(pages)
        self.assertEqual(len(pages),3)
        self.assertEqual(len(idx.quiz()),5)
        self.assertTrue(idx.links('retrieval'))
        self.assertEqual(idx.search('spacing')[0][0],2)
        for page,prompt,opts,answer,line in idx.quiz():
            self.assertIn(answer,opts)
            self.assertIn(line,' '.join(pages[page-1].split()))
            self.assertIn('____',prompt)
    def test_ro(self):
        idx=StudyIndex(['','Învățarea prin exerciții dezvoltă memoria. Memoria susține învățarea prin repetiție.'])
        self.assertEqual(idx.skipped,[1])
        self.assertEqual(idx.search('memoria')[0][0],2)
        self.assertFalse(idx.search('imposibil'))
    def test_empty(self):
        with self.assertRaises(ValueError):StudyIndex([''])
    def test_dashboard(self):
        x=dict(date=date.today().isoformat(),actual=23,min=20,correct=3,tested=4)
        df=frame([x,dict(x,date='2000-01-01')],7)
        self.assertEqual(len(df),1)
        self.assertEqual(df.Error.sum(),3)
