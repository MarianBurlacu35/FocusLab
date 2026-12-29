"""Messenger-style document tutor inside the existing FocusLab Streamlit app."""
from datetime import date
import json
import hashlib
from pathlib import Path
import re

import streamlit as st
from assistant_engine import (StudyStore, Corpus, Ollama, MODELS, MODEL, MAX_FILES,
                              ask, summarize, make_quiz, normalize)
from rewards import CITIES

DB_PATH = Path(__file__).with_name("focuslab.db")
CHAT_ROUTE = "focus_assistant_open"


def jump_to_material(space, name, data):
    store = StudyStore(DB_PATH)
    mid, _ = store.add(space, name, data)
    st.session_state["assistant_scope_" + space] = [mid]
    st.session_state.pop("assistant_cache_" + space, None)
    st.session_state[CHAT_ROUTE] = True
    st.rerun()


def safe_md(text):
    """Treat names, uploaded excerpts and model output as literal Markdown text."""
    text = str(text)
    return re.sub(r"([\\`*_{}\[\]<>#!|~])",r"\\\1",text)


def message_box(message):
    with st.chat_message(message["role"]):
        st.markdown(safe_md(message["text"]))
        for section in message.get("sections",[]):
            st.markdown("**"+safe_md(section["name"])+"**")
            st.caption(section["mode"])
            st.markdown(safe_md(section["text"]))
        sources=message.get("sources",[])
        if sources:
            with st.expander(f"Surse verificabile · {len(sources)} fragmente"):
                for src in sources:
                    st.caption(safe_md(src["name"])+" · "+safe_md(src["location"]))
                    st.markdown(safe_md('"'+src["quote"]+'"'))
        if message.get("mode"):
            st.caption(safe_md(message["mode"]))
        if message.get("quiz_id"):
            st.caption("Testul este disponibil în panoul de evaluare.")
        st.caption(message.get("added","")[:16].replace("T"," · ")+" UTC" if message.get("added") else "")


def intent(prompt):
    p=normalize(prompt).strip()
    lead=r"(?:(?:te rog|vreau sa|vreau|doresc sa|doresc|poti sa|as vrea sa|as vrea|ai putea sa|imi|mi-ai putea)\s+)*"
    verb=r"(?:(?:fa(?:-mi)?|faci|facem|creeaza(?:-mi)?|creezi|genereaza(?:-mi)?|generezi|pregateste(?:-mi)?|pregatesti|da(?:-mi)?|dai|realizeaza|realizezi)\s+)?"
    article=r"(?:(?:un|o|niste|mai multe|the|a)\s+)?"
    if re.match(r"^(?:testeaza-ma|quiz me)\b",p) or re.match("^"+lead+verb+article+r"(?:teste?|quiz(?:uri)?|grile?|set de intrebari)\b",p):
        return "quiz"
    if re.match("^"+lead+verb+article+r"(?:rezum\w*|summary|summari[sz]\w*|sintez\w*)\b",p):
        return "summary"
    return "answer"


def quiz_view(store, space, ids, d, commit):
    tests=store.tests(space,ids)
    if not tests:return
    st.divider()
    st.subheader("Evaluare & rezultate")
    by_id={q["id"]:q for q in tests}
    chosen=st.selectbox("Test",list(by_id),format_func=lambda x:
        f'{by_id[x]["added"][:16].replace("T"," ")} UTC · {len(by_id[x]["questions"])} întrebări · '+
        (f'{by_id[x]["result"]["score"]}/{by_id[x]["result"]["total"]}' if by_id[x]["result"] else "nepredat"),
        key="assistant_quiz_select_"+space+"_"+hashlib.sha256("|".join(sorted(ids)).encode()).hexdigest()[:12])
    quiz=by_id[chosen]
    qlist=quiz["questions"]
    st.caption(quiz["mode"]+" · "+str(len(qlist))+" întrebări generate din "+str(len(ids))+" materiale selectate")
    with st.expander("Acoperirea materialelor"):
        for entry in quiz["coverage"]:
            st.write(safe_md(entry["name"])+f' · {entry["generated"]}/{entry["requested"]} întrebări')
        if any(c["generated"]<c["requested"] for c in quiz["coverage"]):
            st.warning("Unele materiale au prea puțin text sau întrebări validate. Testul conține numai întrebările disponibile.")
    if not quiz["result"]:
        with st.form("assistant_take_"+space+chosen):
            answers=[]
            for i,q in enumerate(qlist,1):
                st.markdown(f"**Întrebarea {i}**")
                st.markdown(safe_md(q["question"]))
                st.caption(safe_md(q["source"]["name"]))
                answers.append(st.radio("Alege răspunsul",range(len(q["options"])),index=None,
                      format_func=lambda j, opts=q["options"]:safe_md(opts[j]),key=f"{chosen}_{i}"))
            if st.form_submit_button("Predă testul",type="primary"):
                if None in answers:st.warning("Răspunde la toate întrebările.")
                else:
                    try:
                        store.submit(space,ids,chosen,answers)
                        st.rerun()
                    except ValueError as exc:st.error(str(exc))
    else:
        result=quiz["result"]
        left,right=st.columns(2)
        left.metric("Scor",f'{result["score"]}/{result["total"]}')
        right.metric("Acuratețe",f'{100*result["score"]/result["total"]:.0f}%')
        st.progress(result["score"]/result["total"])
        for i,(q,a) in enumerate(zip(qlist,result["answers"]),1):
            good=a==q["correct"]
            with st.expander(f'{"✓" if good else "✗"} Întrebarea {i} · {"Corect" if good else "Greșit"}'):
                st.markdown(safe_md(q["question"]))
                st.write("Răspunsul tău · "+safe_md(q["options"][a]))
                st.write("Răspunsul corect · "+safe_md(q["options"][q["correct"]]))
                st.markdown(safe_md(q["explanation"]))
                src=q["source"]
                st.caption(safe_md(src["name"])+" · "+safe_md(src["location"]))
                st.markdown(safe_md('"'+src["quote"]+'"'))
        log_name="Assistant quiz · "+chosen
        if any(x["name"]==log_name for x in d["logs"]):
            st.success("Rezultat adăugat deja în progresul tău XP.")
        else:
            with st.form("assistant_xp_"+space+chosen):
                st.caption("Înregistrează o singură dată scorul și timpul real de lucru în FocusLab.")
                minutes=st.number_input("Minute de studiu",1,180,10)
                city=st.selectbox("Orașul sesiunii",[None]+CITIES,format_func=lambda x:x or "Fără ștampilă")
                if st.form_submit_button("Adaugă la progresul XP"):
                    d["logs"].append(dict(name=log_name,min=minutes,actual=minutes,
                        correct=result["score"],tested=result["total"],date=date.today().isoformat(),
                        note="Asistent personal · test documente",campus=city))
                    commit(d)


def show(d, commit):
    space=d["workspace"]
    store=StudyStore(DB_PATH)
    st.html("""<style>
    .st-key-personal_assistant .stChatMessage {background:transparent!important;padding:8px 0!important;}
    .st-key-personal_assistant [data-testid="stChatMessage"] [data-testid="stChatMessageContent"]{
        border:1px solid #353d55;background:#20283c;border-radius:4px 19px 19px 19px;padding:12px 16px;max-width:90%;width:fit-content;
    }
    .st-key-personal_assistant [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]){
        flex-direction:row-reverse;
    }
    .st-key-personal_assistant [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"]{
        background:#315b80;border-color:#48729b;border-radius:19px 4px 19px 19px;color:#fff;flex:0 1 auto;
    }
    .st-key-personal_assistant [data-testid="stChatMessageContent"] p{overflow-wrap:anywhere;white-space:pre-wrap;}
    .st-key-personal_assistant [data-testid="stChatInput"]{border-radius:24px;}
    </style>""")
    st.title("💬 Asistentul meu de studiu")
    st.caption("Discută cu AI-ul doar pe baza materialelor tale. Documentele și conversațiile rămân pe calculator.")
    all_docs=store.materials(space)
    all_ids=[doc["id"] for doc in all_docs]
    names={doc["id"]:doc["name"] for doc in all_docs}
    scope_state="assistant_scope_"+space
    pending_state="assistant_pending_"+space
    upload_state="assistant_upload_"+space
    if scope_state not in st.session_state:
        st.session_state[scope_state]=all_ids
    else:
        st.session_state[scope_state]=[i for i in st.session_state[scope_state] if i in all_ids]
    if pending_state in st.session_state:
        st.session_state[scope_state]=all_ids

    left,right=st.columns([1,2.35],gap="large")
    with left:
        with st.container(border=True):
            st.subheader("📚 Biblioteca de studiu")
            st.caption(f"{len(all_docs)} / {MAX_FILES} materiale salvate")
            uploader=st.file_uploader("Atașează materiale",type=["pdf","docx","txt","md"],
                       accept_multiple_files=True,key=upload_state+str(st.session_state.get(upload_state,0)),
                       help="Maximum 5 MB/fișier și 150 pagini/PDF. PDF-urile scanate necesită OCR.")
            if st.button("＋ Adaugă în bibliotecă",type="primary",width="stretch",disabled=not uploader):
                imported=0;duplicates=0;errors=[];new=[]
                for f in uploader:
                    try:
                        mid,added=store.add(space,f.name,f.getvalue())
                        new.append(mid)
                        imported+=int(added);duplicates+=int(not added)
                    except Exception as exc:
                        msg=str(exc) if isinstance(exc,ValueError) else "Documentul nu a putut fi citit."
                        errors.append(f"{f.name} · {msg}")
                st.session_state["assistant_import_notice_"+space]=(imported,duplicates,errors)
                st.session_state[scope_state]=list(dict.fromkeys(st.session_state[scope_state]+new))
                st.session_state[upload_state]=st.session_state.get(upload_state,0)+1
                st.session_state.pop("assistant_cache_"+space,None)
                st.rerun()
            notice=st.session_state.pop("assistant_import_notice_"+space,None)
            if notice:
                imported,duplicates,errors=notice
                if imported or duplicates:st.success(f"{imported} materiale adăugate · {duplicates} duplicate ignorate")
                for err in errors:st.error(safe_md(err))
            if st.button("Încarcă exemplul FocusLab",width="stretch"):
                mid,_=store.add(space,"practice.pdf",Path(__file__).with_name("practice.pdf").read_bytes())
                st.session_state[scope_state]=list(dict.fromkeys(st.session_state[scope_state]+[mid]))
                st.rerun()
            if all_docs:
                if st.button("Selectează toate materialele",width="stretch"):
                    st.session_state[scope_state]=all_ids
                ids=st.multiselect("Materiale active în chat",all_ids,format_func=lambda x:
                    names[x]+(" · "+x[:6] if list(names.values()).count(names[x])>1 else ""),key=scope_state)
                st.caption(f"{len(ids)} selectate. Alege unul, mai multe sau întreaga bibliotecă.")
                with st.expander("Administrează documentele"):
                    for doc in all_docs:
                        st.markdown("**"+safe_md(doc["name"])+"**")
                        st.caption(str(len(doc["pages"]))+" pagini / secțiuni cu text")
                        if st.button("Șterge materialul și conversațiile asociate",key="del_"+space+doc["id"],width="stretch"):
                            store.delete_material(space,doc["id"])
                            st.session_state.pop("assistant_cache_"+space,None)
                            st.rerun()
                    st.caption("Ștergerea elimină textul, mesajele și testele care îl folosesc. Rezultatele XP deja înregistrate rămân în jurnal.")
            else:
                ids=[]
                st.info("Adaugă un PDF, DOCX, TXT sau MD pentru a începe.")
        with st.container(border=True):
            st.subheader("Motor AI")
            mode=st.radio("Mod de lucru",["AI local (Ollama)","Căutare locală, fără model"],key="assistant_mode_"+space)
            model=st.selectbox("Model Ollama",MODELS,key="assistant_model_"+space,
                               disabled=mode!="AI local (Ollama)")
            if st.button("Verifică AI-ul local",width="stretch",disabled=mode!="AI local (Ollama)"):
                if Ollama(model).available():st.success("Modelul local este disponibil.")
                else:st.warning("Ollama sau modelul selectat nu este disponibil.")
            with st.expander("Instalare gratuită"):
                st.markdown("[Descarcă Ollama pentru Windows](https://ollama.com/download/windows)")
                st.code("ollama pull "+model,language="powershell")
                st.caption("Pornește Ollama și apasă Verifică AI-ul local. Dacă lipsește modelul, poți lucra cu funcțiile extractive offline.")
                st.caption("Pentru modul exclusiv local, setează OLLAMA_NO_CLOUD=1 și repornește Ollama. Vezi instrucțiunile din README.")
        with st.expander("Datele asistentului"):
            st.download_button("Export materiale, conversații și teste",json.dumps(store.export(space),ensure_ascii=False,indent=2),
                               f"FocusLab_assistant_{space}.json","application/json",width="stretch")
            st.caption("Exportul asistentului este separat de exportul plannerului. Include textul extras și răspunsurile corecte. Păstrează-l privat.")

    with right:
        st.markdown("### Conversație")
        st.caption("● Context activ · "+str(len(ids))+" materiale · Verifică răspunsurile AI în sursele afișate.")
        buttons=st.columns([1,1,1])
        summary_clicked=buttons[0].button("📝 Rezumă",width="stretch",disabled=not ids)
        quiz_clicked=buttons[1].button("🎯 Generează test",width="stretch",disabled=not ids)
        clear_clicked=buttons[2].button("Conversație nouă",width="stretch",disabled=not ids)
        if clear_clicked:
            st.session_state["assistant_confirm_clear_"+space]=True
        if st.session_state.get("assistant_confirm_clear_"+space):
            st.warning("Ștergi conversația și testele pentru selecția actuală? Materialele rămân.")
            y,n=st.columns(2)
            if y.button("Confirmă ștergerea",key="assistant_clear_yes_"+space):
                store.clear_history(space,ids)
                st.session_state["assistant_confirm_clear_"+space]=False
                st.rerun()
            if n.button("Păstrează conversația",key="assistant_clear_no_"+space):
                st.session_state["assistant_confirm_clear_"+space]=False
                st.rerun()
        q_count=st.select_slider("Număr de întrebări",options=[5,10,15,20,30],value=10,key="assistant_count_"+space)
        st.caption("Testul include fiecare material selectat dacă există suficient text. Numărul crește automat până la numărul de materiale, dacă e necesar.")
        history=store.history(space,ids) if ids else []
        with st.container(height=475,border=True,key="personal_assistant"):
            if not history:
                with st.chat_message("assistant"):
                    st.markdown("Salut! Sunt asistentul tău personal de studiu. 📖")
                    st.markdown("Atașează materiale și pune-mi o întrebare, cere un rezumat sau un test. Voi indica documentul și pagina ori secțiunea din care provin informațiile.")
            for msg in history:
                message_box(msg)
        prompt=st.chat_input("Scrie o întrebare despre materialele tale…",disabled=not ids,max_chars=2500,key="assistant_input_"+space)
        action=None
        if summary_clicked:
            prompt="Rezumă materialele selectate."
            action="summary"
        elif quiz_clicked:
            prompt=f"Generează un test de {q_count} întrebări din materialele selectate."
            action="quiz"
        elif pending_state in st.session_state:
            prompt=st.session_state.pop(pending_state)
        if prompt and not action:
            action=intent(prompt)
            # A request specifically for all documents switches scope before sending.
            if re.search(r"\b(?:toate (?:materialele|documentele|cursurile)|intreaga biblioteca|all (?:materials|documents|files))\b",normalize(prompt)) and set(ids)!=set(all_ids):
                st.session_state[pending_state]=prompt
                st.rerun()
        if prompt and ids:
            selected=[x for x in all_docs if x["id"] in ids]
            cache_key="assistant_cache_"+space
            signature=tuple(sorted(ids))
            cached=st.session_state.get(cache_key)
            if not cached or cached[0]!=signature:
                cached=(signature,Corpus(selected))
                st.session_state[cache_key]=cached
            corpus=cached[1]
            llm=Ollama(model) if mode=="AI local (Ollama)" else None
            unavailable=bool(llm and not llm.available())
            if unavailable:llm=None
            with st.spinner("Asistentul analizează materialele… Durata depinde de numărul documentelor și de modelul local."):
                quiz=None
                if action=="summary":
                    reply=summarize(corpus,llm)
                elif action=="quiz":
                    requested=re.search(r"\b(\d{1,2})\s*(?:de\s+)?(?:intrebari|questions)\b",normalize(prompt))
                    count=min(30,max(1,int(requested[1]))) if requested else q_count
                    quiz=make_quiz(corpus,count,llm)
                    if quiz["questions"]:
                        reply=dict(text=f"Am pregătit {len(quiz['questions'])} întrebări. Deschide testul din secțiunea Evaluare & rezultate.",mode=quiz["mode"])
                    else:
                        reply=dict(text="Textul disponibil nu este suficient pentru un test verificabil. Încarcă un material mai amplu.",mode="Test indisponibil")
                        quiz=None
                else:
                    reply=ask(corpus,prompt,llm,history)
                if unavailable:
                    reply["text"]="Modelul Ollama nu este disponibil. Am folosit modul extractiv local.\n\n"+reply["text"]
                try:
                    store.exchange(space,ids,prompt,reply,quiz)
                except ValueError as exc:st.error(str(exc));return
            st.rerun()
        quiz_view(store,space,ids,d,commit)
