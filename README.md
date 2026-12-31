# AutoBot: Fleet and Workshop Assistant

A Streamlit assistant that answers questions about fleet, bookings, payments and workshop jobs from a Google Sheet, with a dashboard and email summaries.

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python |
| App | Streamlit |
| AI | Groq LLM API |
| Data | Google Sheets, pandas |
| Charts | Plotly |
| Deployment | Vercel |

## Architecture

```mermaid
flowchart LR
  U[Signed-in user] --> UI[Streamlit app]
  G[(Google Sheet)] --> L[Data loader] --> UI
  UI --> C[Chat: Groq]
  UI --> D[Dashboard]
  UI --> E[Email report]
```

## Components

| Part | What it does |
|---|---|
| `app.py` | Pages and navigation |
| `auth.py` | Sign-in |
| `data_modules` | Loads the sheet |
| `chat_modules` | Assistant and interaction log |
| `analysis_modules` | AI analysis |
| `report_modules` | Email summaries |
| `ui_modules` | Dashboard charts |

## Run it

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then fill in the values
streamlit run app.py
```

## Access

Every page and endpoint needs a username and password. Set them in `.env` (or your host's environment settings), never in the code:

```
APP_USERS=name1:a-long-password,name2:another-long-password
```

If `APP_USERS` is empty, nobody can sign in. Use HTTPS when deployed.

## Notes

The app reads the sheet through its public link, so anyone holding that link can read the data. Do not put sensitive information in it until the app uses a private service account.
