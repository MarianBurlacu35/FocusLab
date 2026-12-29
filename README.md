# FocusLab
### A local study planner and multi-document AI tutor for university students

**Version 1.2.0 — Personal study assistant**

![Study timer above an illustrated lakeside campus](docs/lake.png)

A student estimates a reading session, checks recall against the original text, and uses the result to plan the next session. FocusLab keeps the study log in a local SQLite database. The separate research scripts compare forecasting methods on undergraduate records.

**Marian-Cosmin Burlacu** · Artificial Intelligence MSc, TUIASI · Independent student project for the FOCUS 2027 application. No university endorsement.

## Run locally
Use Python 3.11 or 3.12. On Windows, extract the entire folder and run Start.bat. A compatible Python installation is required. On macOS or Linux, from the project root run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open the local address printed by Streamlit. Installation requires internet. Weather is opt-in. Before upgrading, stop the old app and copy a backup of focuslab.db into the new project root before starting.

## Personal study assistant

Click **💬 Chat cu asistentul personal** on the main screen or sidebar, or use the button in Reading studio to send an already attached PDF to the assistant.

- Attach PDF, DOCX, TXT or Markdown files, up to 20 files per workspace (5 MB each, PDF up to 150 pages). Text and conversations persist locally in SQLite; duplicate file contents are detected. Scanned PDFs require OCR beforehand.
- Select one document, several documents or all saved materials. Each selection has its own persistent chat and tests. Questions use text retrieval before AI generation, with exact source excerpts and page/section references.
- Request a summary per document or a multiple-choice test. Tests distribute questions across the selected materials when sufficient text exists. Submit answers, review evidence and optionally add the score to XP once.
- When the AI engine is unavailable, the assistant clearly labels extractive search, summaries and verifiable fill-in-the-blank exercises. It does not imitate a generative model.

### Enable the optional local AI engine on Windows

1. Download and install [Ollama](https://ollama.com/download/windows).
2. In PowerShell, download the small multilingual model used by default:

   ```powershell
   ollama pull qwen2.5:3b
   ```

   The model download is about 1.9 GB; inference needs additional RAM/VRAM. Adjust the model choice in the app if needed. No API key or paid AI subscription is required. The model and Ollama are separate downloads and are not included here.

3. To disable Ollama cloud features, run the following and fully quit and restart Ollama (from its tray icon or Start menu):

   ```powershell
   [Environment]::SetEnvironmentVariable("OLLAMA_NO_CLOUD", "1", "User")
   ```

   To store model weights on drive G instead of your system drive, optionally run before downloading:

   ```powershell
   New-Item -ItemType Directory -Force "G:\OllamaModels"
   [Environment]::SetEnvironmentVariable("OLLAMA_MODELS", "G:\OllamaModels", "User")
   ```

   Restart Ollama after changing either setting. The app connects only to its loopback API at `127.0.0.1:11434`. The available model options are locally downloadable model tags.
4. Launch `Start.bat`, open the assistant, and click **Verifică AI-ul local**.

Official references: [Ollama Windows](https://docs.ollama.com/windows), [local-only configuration](https://docs.ollama.com/faq), [model card and licence](https://ollama.com/library/qwen2.5:3b). FocusLab does not bundle or redistribute model weights. Generative answers and quizzes can be imperfect even when a source quote is verified. For long materials, summaries use representative passages across the document; they are not exhaustive.

### Storage and upgrading

Stop the running app and back up your existing `focuslab.db` before updating. Copy the DB to the new project root (or update only the source files of an existing checkout). The new tables are created automatically; the original planner tables are unchanged. Materials and chats are stored as extracted text, not the original uploaded binary. The assistant screen has its own private JSON export; the planner JSON does not contain assistant data. Resetting the workspace clears both datasets. Do not commit the database, private exports or documents.

The standalone campus HTML remains an ambient study timer. It cannot run Ollama or the Streamlit chat backend through GitHub Pages. Use the local Python application for the assistant.

## A two-minute walkthrough
1. Select **demo**. Choose a city using the arrows and start the timer.
2. Open **Reading studio**, select the practice chapter and search for “spacing”. Check the page reference and open **Concept map**.
3. Answer the quiz. Review source excerpts, then log the score once with the actual duration.
4. Open **Dashboard**, filter by date and check the number of questions. Add a suggested task from **Suggestions**.
5. Open **Today** to save a flashcard, schedule recall, or leave a note for the next session.

## Evidence and limits
Five fixed methods were tested across 17 held-out programmes. The previous-term pass rate achieved 10.64 percentage points MAE. Ridge achieved 19.10 points RMSE. These figures describe an academic dataset. The effect of using FocusLab on student learning has yet to be measured.

- [Validation report and pilot protocol](docs/validation.md)
- [Architecture and data boundaries](docs/architecture.md)
- [English application pitch](docs/FocusLab_FOCUS.html) · download and open locally
- [Presentation notes and CV wording](docs/FOCUS.md)
- [Setup and troubleshooting](docs/operations.md)
- [Terms, privacy and cookies in Romanian](policies.md)

## Reproduce the analysis
Run from the root with the virtual environment activated.

```sh
python model.py
python validate.py
python -m unittest -v
```

The first command recreates the historical split. The second runs the leave-one-programme-out experiment. The tests check saved predictions against the input dataset. See research/ for machine-readable evidence. The optional notebook reproduces the original experiment. GitHub Actions configuration is included for Python 3.12.

## Data attribution and use
Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). [Predict Students’ Dropout and Academic Success](https://doi.org/10.24432/C5MC89). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Five columns were retained and renamed. Ratios and evaluation tables are derived. Weather illustrations use [Open-Meteo](https://open-meteo.com/) under CC BY 4.0 when enabled. The integrated free service is intended for non-commercial use.

Do not deploy this local application to a shared server. Do not commit study records, private PDFs or exports. The dataset licence applies to its data. No separate open-source licence has been selected for the application.
