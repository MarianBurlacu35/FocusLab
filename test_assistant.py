import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from docx import Document
from assistant_engine import (StudyStore, Corpus, ask, summarize, make_quiz, validate_questions,
                              extract_file, validated_sources, Ollama, NO_EVIDENCE)
from assistant_ui import intent

A=b"Gradient descent updates model parameters using the learning rate. Optimization reduces the objective by following the gradient. Regularization penalizes large coefficients and can improve generalization. Training compares predicted labels with known labels."
B=("Fotosinteza transformă energia luminoasă în energie chimică în cloroplastele plantelor. "
   "Clorofila absoarbe lumina, iar plantele utilizează dioxid de carbon și apă. "
   "Oxigenul este eliberat în procesul de fotosinteză.").encode()


class MockModel:
    model="test-model"
    def generate(self,system,user):
        obj=json.loads(user)
        ex=obj["excerpts"][0]
        if "questions" in obj["task"].lower() and "create" in obj["task"].lower():
            return {"questions":[{"question":"Which material concept is used in the example?",
                    "options":[ex["text"].split()[0],"not in excerpt","unknown response","none"],"correct":0,
                    "explanation":"See the text.", "source":{"id":ex["id"],"quote":ex["text"][:75]}}]}
        return {"answer":"Supported response","sources":[{"id":ex["id"],"quote":ex["text"][:75]}]}


class StudyAssistantTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/"test.db"
        self.store=StudyStore(self.path)
        self.a,added=self.store.add("personal","ML.txt",A)
        self.assertTrue(added)
        self.b,_=self.store.add("personal","Biologie.md",B)
        self.docs=self.store.materials("personal")
        self.corpus=Corpus(self.docs)
    def tearDown(self):
        self.temp.cleanup()
    def test_persistence_and_dedup(self):
        ident,added=self.store.add("personal","other.txt",A)
        self.assertEqual(ident,self.a)
        self.assertFalse(added)
        self.assertEqual(len(StudyStore(self.path).materials("personal")),2)
        self.assertEqual(self.store.materials("demo"),[])
        self.store.add("demo","ML.txt",A)
        self.assertEqual(len(self.store.materials("demo")),1)
    def test_material_formats(self):
        doc=Document()
        doc.add_paragraph("This is an example of a saved Word document for review.")
        doc.add_table(rows=1,cols=1).cell(0,0).text="Example table entry."
        b=io.BytesIO();doc.save(b)
        pages=extract_file("course.docx",b.getvalue())
        self.assertEqual(len(pages),2)
        self.assertEqual(len(extract_file("practice.pdf",Path(__file__).with_name("practice.pdf").read_bytes())),3)
        for name,data in [("empty.txt",b""),("fake.exe",A),("scan.txt",b" ")]:
            with self.assertRaises(ValueError):extract_file(name,data)
    def test_retrieval_scope(self):
        found=self.corpus.search("Explain gradient descent")
        self.assertEqual(found[0].material,self.a)
        self.assertIn("Gradient descent",found[0].text)
        self.assertEqual(ask(self.corpus,"unicorns in space")["text"],NO_EVIDENCE)
        narrow=Corpus([x for x in self.docs if x["id"]==self.a])
        self.assertEqual(ask(narrow,"fotosinteză")["text"],NO_EVIDENCE)
    def test_model_sources_validation(self):
        answer=ask(self.corpus,"gradient",MockModel())
        self.assertEqual(answer["text"],"Supported response")
        self.assertTrue(answer["sources"])
        self.assertEqual(answer["sources"][0]["material"],self.a)
        p=self.corpus.search("gradient")
        self.assertFalse(validated_sources([{"id":"S1","quote":"not a real excerpt at all"}],p))
        self.assertFalse(validated_sources([{"id":"S999","quote":p[0].text}],p))
        self.assertFalse(validate_questions([{"question":"A wrong question", "options":["a","a","b","c"],
            "correct":0,"source":{"id":"S1","quote":p[0].text}}],p,1))
        self.assertFalse(validate_questions([{"question":"Fabricated answer?", "options":["Alien technology","gradient","model","rate"],
            "correct":0,"source":{"id":"S1","quote":p[0].text}}],p,1))
    def test_summary_covers_both(self):
        for model in (None,MockModel()):
            s=summarize(self.corpus,model)
            self.assertEqual(len(s["sections"]),2)
            self.assertEqual({x["material"] for x in s["sources"]},{self.a,self.b})
    def test_quiz_and_score(self):
        quiz=make_quiz(self.corpus,6,seed=42)
        self.assertEqual({q["source"]["material"] for q in quiz["questions"]},{self.a,self.b})
        self.assertEqual(len(quiz["coverage"]),2)
        self.assertGreaterEqual(len(quiz["questions"]),2)
        for q in quiz["questions"]:
            self.assertIn(q["options"][q["correct"]].lower(),q["source"]["quote"].lower())
            self.assertEqual(len(set(q["options"])),4)
        ids=[self.a,self.b]
        reply=self.store.exchange("personal",ids,"test",{"text":"ready"},quiz)
        test_id=reply["quiz_id"]
        with self.assertRaises(ValueError):self.store.submit("personal",ids,test_id,[])
        good=[q["correct"] for q in quiz["questions"]]
        result=self.store.submit("personal",ids,test_id,good)
        self.assertEqual(result["score"],len(good))
        self.assertEqual(self.store.submit("personal",ids,test_id,[(a+1)%4 for a in good]),result)
        self.assertEqual(len(self.store.tests("personal",ids)),1)
        self.assertFalse(self.store.tests("personal",[self.a]))
        self.assertFalse(self.store.tests("demo",ids))
        self.assertEqual(len(self.store.history("personal",ids)),2)
        self.assertFalse(self.store.history("personal",[self.a]))
        self.assertEqual(len(self.store.export("personal")["tests"]),1)
        self.store.delete_material("personal",self.b)
        self.assertFalse(self.store.tests("personal",ids))
        self.assertFalse(self.store.history("personal",ids))
        self.assertEqual(len(self.store.materials("personal")),1)
    def test_model_quiz_validated(self):
        q=make_quiz(self.corpus,2,MockModel(),seed=42)
        self.assertEqual(len(q["questions"]),2)
        self.assertTrue(all(x["mode"]=="AI local" for x in q["questions"]))
    def test_model_failure_gets_extractive(self):
        class Broken(MockModel):
            def generate(self,*args):raise RuntimeError("unavailable")
        self.assertIn("extrase",ask(self.corpus,"gradient",Broken())["mode"])
        self.assertEqual(len(summarize(self.corpus,Broken())["sections"]),2)
        self.assertEqual(make_quiz(self.corpus,2,Broken(),seed=42)["mode"],"Exerciții din text")
    def test_chat_intents(self):
        self.assertEqual(intent("Fă-mi un test din toate materialele"),"quiz")
        self.assertEqual(intent("Rezumă documentul"),"summary")
        self.assertEqual(intent("Ce este un test statistic?"),"answer")
    def test_local_transport(self):
        local=Ollama()
        with patch.object(local,"_request",return_value={"models":[{"name":local.model}]}):
            self.assertTrue(local.available())
        with self.assertRaises(ValueError):Ollama("cloud-server")

if __name__=="__main__":
    unittest.main()
