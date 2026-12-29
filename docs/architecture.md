# Architecture · FocusLab 1.0

A single local Streamlit process serves the UI. SQLite persists workspace changes. A browser frame renders the timer, procedural landscape and optional weather.

```mermaid
flowchart TD
  UI[Streamlit] --> Reader[Reading studio]
  Reader --> Index[TF-IDF and latent vectors]
  Index --> Quiz[Quiz with references]
  Quiz -->|Explicit save| DB[(Local SQLite)]
  UI --> Plan[Planner and journal]
  Plan --> DB
  DB --> Stats[Dashboard and rewards]
  DB --> Coach[Study suggestions]
  Coach -->|User accepts| Plan
  UI --> Lab[Research lab]
  Data[UCI extract] --> Lab
  UI --> Scene[Campus scene]
  Scene -->|Optional| Weather[Open-Meteo]
```

| Boundary | Implementation | Data |
|---|---|---|
| UI | app.py, lake.html | Form state, scene and timer |
| Persistence | core.py | Workspace, tasks, results and profile, protected by revision checks |
| Learning | reader.py, studio.py | In-memory text, sparse TF-IDF and optional truncated SVD |
| Feedback | coach.py, dashboard.py, rewards.py, xp.py | Rule-based practice suggestions and derived aggregates |
| Experiment | prepare.py, model.py, validate.py, lab.py | Public data, split metadata and local estimators |

The effort estimator fits one multiplier through the origin after three recorded completions. It is bounded to 0.5–2. The retrospective comparison respects completion order. Manual inputs can contain errors. The graph counts co-occurrences within extracted passages. The quiz checks a masked token against its source. Neither operation validates conceptual understanding.

The local process receives uploaded PDFs. It does not send documents to an external model. Explicit quiz logging stores a text fingerprint and numeric results. Switching workspaces is not authentication. Back up the database before upgrading. Keep untrusted PDFs out of the application. Review policies.md before enabling weather.
