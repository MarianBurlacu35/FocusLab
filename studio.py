from datetime import date
from pathlib import Path
import math,html
import streamlit as st
from reader import StudyIndex,read_pdf
from rewards import CITIES

def graph(root,links):
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 340" role="img" aria-label="Term co-occurrences">']
    nodes=[]
    for i,(name,count,_) in enumerate(links):
        ang=2*math.pi*i/len(links)
        x=380+270*math.cos(ang)
        y=170+138*math.sin(ang)
        svg.append(f'<path d="M380 170 L{x} {y}" stroke="#77bdaa" stroke-opacity=".65" stroke-width="{min(9,1+count)}"/>')
        nodes.append((x,y,name+' · '+str(count),'#224d50','#edfff6'))
    nodes.append((380,170,root,'#f8bf89','#212337'))
    for x,y,name,bg,fg in nodes:
        svg.append(f'<rect x="{x-91}" y="{y-19}" width="182" height="38" fill="{bg}" rx="16"/><text x="{x}" y="{y+5}" font-size="{min(16,292/len(name))}" text-anchor="middle" fill="{fg}">{html.escape(name)}</text>')
    return ''.join(svg)+'</svg>'

def show(d,commit):
    st.subheader('Reading studio')
    st.caption('Local text extraction · English & Romanian · up to 5 MB, 150 pages. Scanned pages require prior OCR. Only upload materials you may use.')
    w=d['workspace']
    key='doc_'+w
    file=st.file_uploader('Choose a course PDF',type='pdf',key='pdf'+w)
    demo=st.checkbox('Explore the included practice chapter',key='sample'+w,disabled=file is not None)
    if file is None and not demo:
        st.session_state.pop(key,None)
        return
    token=file.file_id if file else 'sample'
    if st.session_state.get(key,(None,))[0]!=token:
        st.session_state.pop(key,None)
        try:
            pages=read_pdf(file.getvalue() if file else Path(__file__).with_name('practice.pdf').read_bytes())
            idx=StudyIndex(pages)
        except ValueError as error:
            st.warning(str(error));return
        except Exception:
            st.warning('Unable to extract this PDF. Try a text-based export.');return
        st.session_state[key]=(token,idx,len(pages))
    if st.button("💬 Discută acest PDF cu asistentul personal",type="primary",key="studio_chat_"+w):
        from assistant_ui import jump_to_material
        try:
            jump_to_material(w,file.name if file else "practice.pdf",
                             file.getvalue() if file else Path(__file__).with_name("practice.pdf").read_bytes())
        except ValueError as exc:
            st.warning(str(exc))
    _,idx,size=st.session_state[key]
    prefix=w+idx.digest
    st.caption(f'{size} pages · {len(idx.items)} passages · {len(idx.terms)} indexed terms · TF-IDF'+(' + latent semantic analysis' if idx.svd else ''))
    if idx.skipped:st.warning('No readable passages on pages '+', '.join(map(str,idx.skipped)))
    mode=st.radio('Activity',['Key passages','Search','Concept map','Quiz'],horizontal=True,key='mode'+prefix)
    if mode in ['Key passages','Search']:
        if mode=='Search':
            query=st.text_input('Search by concept or phrase',key='query'+prefix)
            entries=idx.search(query)
            if query and not entries:st.info('No matching passage. Try a term used in the PDF.')
        else:
            st.write(' · '.join(idx.keywords[:10]))
            st.caption('Extractive overview in reading order. References use PDF page positions.')
            entries=idx.summary()
        for page,text in entries:
            st.caption(f'PAGE {page}')
            st.text(text)
    elif mode=='Concept map':
        root=st.selectbox('Central term',idx.keywords,key='root'+prefix)
        links=idx.links(root)
        if not links:
            st.info('No neighbouring terms in this passage.');return
        st.caption('Edge weight counts shared passages. A link does not establish a causal or logical relationship.')
        svg=graph(root,links)
        st.image(svg,width='stretch')
        st.download_button('Download SVG',svg,'FocusLab_map.svg','image/svg+xml')
        st.dataframe([{'Term':n,'Shared passages':c,'Pages':', '.join(map(str,p))} for n,c,p in links],hide_index=True)
    else:
        qs=idx.quiz()
        if not qs:
            st.info('Too few distinct passages for a quiz. Try a longer chapter.');return
        st.caption('Choose the exact missing term. Each question uses one passage from the document.')
        estimate=st.number_input('Estimated session minutes before starting',1,180,15,key='estimate'+prefix)
        with st.form('quiz'+prefix):
            answers=[]
            for i,(pg,prompt,opts,answer,line) in enumerate(qs):
                st.text(prompt)
                answers.append(st.radio(f'Question {i+1}',opts,index=None,horizontal=True,key=prefix+str(i)))
            if st.form_submit_button('Check answers'):
                if None in answers:st.warning('Answer every question first.')
                else:st.session_state['result'+prefix]=answers
        checked=st.session_state.get('result'+prefix)
        if checked:
            score=sum(answer==q[3] for answer,q in zip(checked,qs))
            st.metric('Last submitted score',f'{score} / {len(qs)}')
            for i,(pg,_,_,answer,text) in enumerate(qs):
                with st.expander(f"{'✓' if checked[i]==answer else '×'} {i+1} · {answer} · page {pg}"):
                    st.text('Your answer: '+checked[i]+'\n'+text)
            name='Reading quiz · '+idx.digest
            if any(row['name']==name for row in d['logs']):
                st.info('Already logged. Practice again without additional XP.')
            else:
                with st.form('record'+prefix):
                    minutes=st.number_input('Minutes spent reading and answering',1,180,10)
                    campus=st.selectbox('Session city',[None]+CITIES,format_func=lambda x:x or 'No stamp')
                    st.caption('Saves the document fingerprint, score, duration, date and optional city. The planned and actual durations inform future estimates.')
                    if st.form_submit_button('Log last score once'):
                        d['logs'].append(dict(name=name,min=estimate,actual=minutes,correct=score,tested=len(qs),date=date.today().isoformat(),note='Reading studio',campus=campus))
                        commit(d)
