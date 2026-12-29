# FocusLab
### A local study planner and reading companion for university students

![Study timer above an illustrated lakeside campus](docs/lake.png)

A student estimates a reading session, checks recall against the original text, and uses the result to plan the next session. FocusLab keeps the study log in a local SQLite database. The separate research scripts compare forecasting methods on undergraduate records.

**Marian-Cosmin Burlacu** · Artificial Intelligence MSc, TUIASI · Independent student project for the FOCUS 2027 application. No university endorsement.

## Run locally
Use Python 3.11 or 3.12. On Windows, extract the entire folder and run Start.bat with the Python launcher installed. On macOS or Linux, from the project root run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open the local address printed by Streamlit. Installation requires internet. Weather is opt-in. Before upgrading, stop the old app and copy a backup of focuslab.db into the new project root before starting.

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
