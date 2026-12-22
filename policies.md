## Termeni și condiții
**FocusLab 1.0 · 22 decembrie 2026 · Ediție locală pentru studiu individual**

FocusLab este un proiect studențesc independent al lui Marian-Cosmin Burlacu. Denumirile universităților și ale alianței INGENIUM identifică sursele de inspirație ale scenelor. Aplicația nu reprezintă universitățile, nu gestionează înscrieri Erasmus și nu emite documente academice.

Prin rularea aplicației poți organiza activități, nota rezultate și utiliza instrumentele de reflecție în scop personal, necomercial. Folosește date proprii. Pentru exercițiul în perechi păstrează o concluzie comună anonimă. Nu introduce nume de colegi, identificatori universitari, informații medicale sau parole. Importă numai fișiere JSON de încredere. Importul înlocuiește întregul spațiu ales, inclusiv inventarul. Păstrează un export înainte de import.

Cronometrul nu verifică activitatea. Minutele, notele și răspunsurile sunt declarate de utilizator. Recomandările folosesc istoricul local și pot fi inexacte. XP, insignele și monedele sunt simbolice, fără valoare monetară, transfer sau răscumpărare. Corectarea istoricului poate reduce soldul disponibil. Nu se acordă credite ECTS. Nu există abonamente, plăți, reclame, newsletter sau conturi online.

Vremea afișată este o estimare de model, furnizată de [Open-Meteo](https://open-meteo.com/en/terms) și transformată în efecte vizuale sub [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Nu o folosi ca avertizare de siguranță. Serviciul gratuit integrat este destinat utilizării necomerciale. Disponibilitatea sa poate varia. Funcțiile de studiu rămân accesibile offline după instalare.

Acești termeni privesc versiunea locală. Nu se limitează drepturile obligatorii prevăzute de lege. Nu expune serverul local pe internet sau într-o rețea partajată. Nu există autentificare sau separare între utilizatori ai aceluiași calculator.

---
## Politica de confidențialitate
 
**Reading studio și Dashboard.** PDF-ul este transferat de browser procesului Streamlit local. Paginile, termenii, fragmentele și indexul sunt procesate în memoria sesiunii, fără API extern sau salvarea PDF-ului în SQLite. Elimină fișierul și închide sesiunea după utilizare. Pentru eliberarea memoriei oprește aplicația. La salvarea explicită a unui quiz se înregistrează un identificator derivat din text, numărul de răspunsuri corecte și totale, minutele estimate și reale, data și orașul opțional. Aceste înregistrări intră în planificare, recomandări, XP și exportul JSON. Dashboardul agregă istoricul local. Fișierele SVG și CSV descărcate rămân pe dispozitiv până când le ștergi. Folosește numai materiale de încredere pe care ai permisiunea să le procesezi.
 
**Studiu și cercetare.** Study coach folosește reguli locale pentru durata activităților, notele și răspunsurile declarate. Acceptarea unei sugestii adaugă o activitate în baza locală. În Research lab, numărul de discipline înscrise și promovate din scenariul ales rămâne în sesiune. Modelele sunt antrenate local pe un extras UCI, separat de jurnalul propriu. Datele personale nu sunt utilizate la antrenarea acestor modele.
**Versiunea 1.0 · 22 decembrie 2026**

**Unde circulă datele.** Interfața din browser comunică cu procesul Python de pe calculatorul tău la 127.0.0.1. Autorul nu primește datele de studiu prin aplicație. Spațiile personal și demo sunt separate logic în același fișier SQLite, focuslab.db. Fișierul nu este criptat de aplicație. Persoanele care au acces la fișierele tale sau la serverul local pot citi datele. Evită directoarele sincronizate dacă dorești să păstrezi datele exclusiv pe dispozitiv.

**Formulare și utilizare.** Titlul, durata estimată, termenul și capacitatea zilnică generează planul. Minutele reale și data finalizării permit calcularea erorii și a factorului personal de estimare. Notele, autoevaluările, orașul declarat și activitățile alimentează progresul. Jurnalul, răspunsurile la lectură și ideea pentru atelier sunt păstrate pentru consultare. Preferințele avatarului și inventarul sunt în același fișier. Nu există decizii automate privind admiterea, evaluarea oficială sau accesul la educație.

**Ce părăsește dispozitivul.** Numai dacă alegi Local weather sau Forecast +3h (ora întreagă curentă plus trei ore), browserul solicită api.open-meteo.com folosind coordonatele fixe ale orașului afișat. Furnizorul vede IP-ul conexiunii, URL-ul cu coordonate și informațiile tehnice ale cererii. Nu se accesează GPS-ul. Nu se trimit jurnalul, notele sau alte date din formulare. Cererea omite acreditările și referentul. Datele meteo se reutilizează circa 15 minute în memoria scenei. Solicitările se reiau cât timp modul este activ și scena vizibilă. Selectează Offline pentru oprire. Oprirea nu șterge cererile anterioare. [Open-Meteo](https://open-meteo.com/en/terms) indică eliminarea jurnalelor individuale după 90 de zile și păstrarea statisticilor agregate. Pentru solicitări privind aceste jurnale consultă contactul din politica furnizorului. Linkurile externe deschid paginile altor operatori. Instalarea bibliotecilor Python contactează registrul de pachete configurat pe calculator.

**Control și durată.** Datele persistă fără termen automat până la modificare, înlocuire sau ștergere. Export JSON descarcă o copie a spațiului activ. Fișierul încărcat la import este procesat în memorie, iar câmpurile acceptate se salvează în SQLite. Poți corecta rezultatele în Learning passport sau edita un export și reimporta copia corectată. Ștergerea din bara laterală resetează spațiul selectat. Demo se reinițializează cu exemple. Pentru eliminarea completă, oprește aplicația, închide filele și șterge focuslab.db, fișierele SQLite auxiliare, exporturile și copiile de rezervă. Ștergerea logică nu garantează suprascrierea fizică.

**Limitele acestei informări.** Ediția este concepută pentru uz personal local. Pentru o prelucrare supusă RGPD, persoana vizată poate avea, în condițiile legii, drepturi de acces, rectificare, ștergere, restricționare, opoziție, portabilitate, retragere a consimțământului și plângere la [ANSPDCP](https://www.dataprotection.ro/). O instituție care dorește să o utilizeze cu studenți trebuie să stabilească înainte operatorul, contactul, temeiurile, destinatarii, eventualele transferuri și termenele proprii. Această informare nu acoperă o implementare publică.

---
## Politica de cookies și stocare locală
**Versiunea 1.0 · 22 decembrie 2026**

FocusLab nu integrează publicitate, pixeli de urmărire sau instrumente de analiză a vizitatorilor. Raportarea statisticilor Streamlit este dezactivată în configurația distribuită. Nu există autentificare prin platforme terțe.

**Elemente tehnice.** Streamlit folosește cookie-ul `_streamlit_xsrf` pentru protecția cererilor și încărcarea fișierelor. Este o funcție de securitate a serverului local. Durata efectivă este indicată în browser la datele site-ului local și depinde de versiunea Streamlit. În sesiunea testată, cheia `stActiveTheme-/-v2` din localStorage păstrează tema interfeței până la modificare sau ștergere. Browserul poate păstra resurse în cache și preferințe tehnice ale interfeței. Blocarea cookie-urilor tehnice poate împiedica importul.

**Preferințe și efecte.** Orașul inițial și avatarul salvate prin Apply style se află în SQLite. Scena nu mai scrie cheia focusAtlas din versiunile precedente. Setările temporare pentru sunet, cronometru, vreme și animație sunt păstrate în memoria scenei până la reîncărcare. Sunetul este sintetizat pe dispozitiv. Cererile meteo se fac fără cookie-uri de autentificare și sunt dezactivate inițial. Opțiunile Sim sunt locale.

**Ștergere.** În setările browserului caută datele site-ului 127.0.0.1 sau localhost și șterge-le după închiderea aplicației. Pentru versiunile HTML vechi șterge separat datele fișierelor locale din browser. Această operație nu elimină baza SQLite. Pentru aceasta folosește pașii din politica de confidențialitate.
