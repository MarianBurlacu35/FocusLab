"""Repeatable UI smoke test. Never accesses the real study database."""
from pathlib import Path
import tempfile
import shutil
import subprocess
import sys
import os

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix="focuslab-ui-") as directory:
        target = Path(directory)
        for file in ROOT.glob("*.py"):
            shutil.copyfile(file, target / file.name)
        for name in ("practice.pdf", "lake.html", "policies.md"):
            shutil.copyfile(ROOT / name, target / name)
        shutil.copytree(ROOT / ".streamlit", target / ".streamlit",
                        ignore=shutil.ignore_patterns("secrets.toml"))
        (target / "scripts").mkdir()
        worker = target / "scripts" / Path(__file__).name
        shutil.copyfile(__file__, worker)
        env = dict(os.environ, PYTHONPATH=str(target))
        subprocess.run([sys.executable, str(worker), "--worker"],
                       cwd=target, env=env, check=True)


def run_smoke():
    from streamlit.testing.v1 import AppTest
    from assistant_engine import StudyStore

    at=AppTest.from_file(str(Path("app.py").resolve()),default_timeout=30).run()
    def btn(part):return next(b for b in at.button if part in b.label)
    def perform(widget):
        widget.run()
        if at.exception:raise RuntimeError([x.message for x in at.exception])
    def check(cond,label):
        assert cond,label
        print("PASS:",label)
    perform(at.button(key="assistant_main_open").click())
    check(bool(at.chat_input),"main assistant opens")
    uploader=at.get("file_uploader")[0]
    text1=b"Gradient descent updates model parameters using the learning rate. Optimization reduces the objective by following the gradient. Regularization penalizes large coefficients and can improve generalization. Training compares predicted labels with known labels."
    text2=("Fotosinteza transformă energia luminoasă în energie chimică în cloroplastele plantelor. Clorofila absoarbe lumina, iar plantele utilizează dioxid de carbon și apă. Oxigenul este eliberat în procesul de fotosinteză.").encode()
    perform(uploader.set_value([("ML.txt",text1,"text/plain"),("Bio.txt",text2,"text/plain")]))
    perform(btn("Adaugă în bibliotecă").click())
    check(len(at.multiselect[0].value)==2,"upload two documents")
    store=StudyStore(Path("focuslab.db"))
    docs=store.materials("personal")
    ids=[d["id"] for d in docs]
    check(len(docs)==2,"both saved in SQLite")
    perform(at.radio(key="assistant_mode_personal").set_value("Căutare locală, fără model"))
    perform(at.multiselect[0].set_value([ids[0]]))
    perform(at.chat_input[0].set_value("gradient"))
    check(len(store.history("personal",[ids[0]]))==2,"single document scope")
    perform(at.chat_input[0].set_value("Fă-mi un test din toate materialele"))
    check(len(at.multiselect[0].value)==2,"all-document request switches scope")
    tests=store.tests("personal",ids)
    check(len(tests)==1,"combined test persisted")
    check({q["source"]["material"] for q in tests[0]["questions"]}==set(ids),"combined test covers each document")
    perform(btn("Rezumă").click())
    check(len(store.history("personal",ids))==4,"multi-document summary persisted")
    for r in at.radio:
        if r.label=="Alege răspunsul":r.set_value(0)
    perform(btn("Predă testul").click())
    check(bool(store.tests("personal",ids)[0]["result"]),"test graded")
    perform(btn("Adaugă la progresul XP").click())
    check(any("Rezultat adăugat deja" in x.value for x in at.success),"XP score logged once")
    perform(at.radio[-1].set_value("demo"))
    check(len(store.materials("demo"))==0,"demo workspace isolated")
    perform(at.radio[-1].set_value("personal"))
    check(len(at.multiselect[0].value)==2,"return to personal workspace")
    perform(at.button(key="assistant_main_back").click())
    check(not at.exception,"return to existing FocusLab features")
    at2=AppTest.from_file(str(Path("app.py").resolve()),default_timeout=30).run()
    at2.button(key="assistant_main_open").click().run()
    check(len(at2.multiselect[0].value)==2,"documents persist on fresh session")
    print("ALL UI CHECKS PASS")


if __name__ == "__main__":
    if "--worker" in sys.argv:
        run_smoke()
    else:
        main()
