"""Small, offline, extractive reading index. Page numbers are one-based PDF positions."""
import io,re,random,hashlib
import numpy as np
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer,ENGLISH_STOP_WORDS
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity

STOP=sorted(set(ENGLISH_STOP_WORDS)|set('care este sunt pentru prin sau din acest aceasta acestea astfel între intre unei unui toate poate atunci dacă daca două după fără mai deci cum fost când sub fiecare alte asupra foarte precum acestea exemplu dintre despre poate the using page figure slide chapter'.split()))
def read_pdf(data):
    if len(data)>5*1024**2:raise ValueError('Limit: 5 MB per file.')
    pdf=PdfReader(io.BytesIO(data))
    if pdf.is_encrypted:raise ValueError('Use an unencrypted PDF.')
    if len(pdf.pages)>150:raise ValueError('Split the PDF into parts of 150 pages or less.')
    pages=[]
    for page in pdf.pages:
        pages.append(page.extract_text() or '')
        if sum(map(len,pages))>600000:raise ValueError('Split this long document into chapters.')
    return pages

def pattern(word):
    return r'(?<!\w)'+re.escape(word)+r'(?!\w)'

class StudyIndex:
    def __init__(self,pages):
        self.items=[]
        self.skipped=[]
        for i,page in enumerate(pages,1):
            page=re.sub(r'(?<=\w)-\s*\n(?=\w)','',page)
            lines=re.split(r'(?<=[.!?])\s+|\n\s*\n|\n(?=[•▪])',page)
            before=len(self.items)
            for line in lines:
                words=line.split()
                for j in range(0,len(words),65):
                    s=' '.join(words[j:j+65])
                    if len(s)>=24:self.items.append((i,s))
            if before==len(self.items):self.skipped.append(i)
        if not self.items:raise ValueError('No usable text. Run OCR on scanned pages before uploading.')
        if len(self.items)>4000:raise ValueError('Too many passages. Please split this chapter.')
        self.vec=TfidfVectorizer(stop_words=STOP,token_pattern=r'(?u)\b[^\W\d_]{3,}\b',max_features=4000,sublinear_tf=True)
        self.x=self.vec.fit_transform([s for _,s in self.items])
        self.terms=self.vec.get_feature_names_out()
        self.svd=None
        if min(self.x.shape)>=6:
            self.svd=TruncatedSVD(n_components=min(32,min(self.x.shape)//2),random_state=42)
            self.z=self.svd.fit_transform(self.x)
        self.order=np.argsort(-np.asarray(self.x.sum(axis=0)).ravel(),kind='stable')
        self.keywords=[str(self.terms[j]) for j in self.order[:30]]
        self.digest=hashlib.sha256(repr(self.items).encode()).hexdigest()[:16]

    def search(self,query,n=5):
        q=self.vec.transform([query])
        if not q.nnz:return []
        scores=(self.x@q.T).toarray().ravel()
        if self.svd is not None:
            scores=.75*scores+.25*cosine_similarity(self.z,self.svd.transform(q)).ravel()
        return [self.items[j] for j in np.argsort(-scores)[:n] if scores[j]>.025]

    def summary(self):
        order=np.argsort(-cosine_similarity(self.x,np.asarray(self.x.mean(axis=0))).ravel())
        selected=[]
        for i in order:
            if selected and cosine_similarity(self.x[i],self.x[selected]).max()>.68:continue
            selected.append(i)
            if len(selected)==4:break
        return [self.items[i] for i in sorted(selected)]

    def links(self,term):
        col=self.vec.vocabulary_[term]
        found=np.flatnonzero(self.x[:,col].toarray().ravel())
        counts=(self.x[found]>0).sum(axis=0).A1
        return [(str(self.terms[i]),int(counts[i]),sorted({self.items[j][0] for j in found if self.x[j,i]}))
                for i in np.argsort(-counts,kind='stable') if i!=col and counts[i]>0][:8]

    def quiz(self):
        rng=random.Random(self.digest)
        questions=[]
        used=set()
        for word in self.keywords:
            for page,line in self.search(word,12):
                if line in used or not 42<=len(line)<=400:continue
                if not re.search(pattern(word),line,re.I):continue
                pool=[s for s in self.keywords if not re.search(pattern(s),line,re.I)]
                if len(pool)<2:continue
                options=[word]+rng.sample(pool,min(3,len(pool)))
                rng.shuffle(options)
                questions.append((page,re.sub(pattern(word),'____',line,flags=re.I),options,word,line))
                used.add(line)
                break
            if len(questions)==5:break
        return questions
