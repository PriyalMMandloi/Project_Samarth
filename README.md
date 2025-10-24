# Project_Samarth — Prototype Q&A over Indian Agri Data

This repository contains a lightweight, local prototype for **Project Samarth**:
an intelligent Q&A prototype that answers simple natural language questions
from the provided agriculture dataset.

## What I included
- `data/Session_245_AU1628_1.1.csv` — the dataset you uploaded (from Ministry of Agriculture).
- `app/data_preprocessing.py` — loader and normalizer that writes a small SQLite DB.
- `app/query_engine.py` — simple NL query interpreter and executor (pandas/sqlite-based).
- `frontend/interface.py` — Streamlit frontend (chat-like input + answers).
- `requirements.txt` — Python dependencies.

## How to run (local)
1. Create a virtualenv and install requirements:
   ```bash
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
2. Prepare data (optional — Streamlit button will also prepare):
   ```bash
   python -c "from app.data_preprocessing import prepare; prepare()"
   ```
3. Run the Streamlit app:
   ```bash
   streamlit run frontend/interface.py
   ```

## Notes & Assumptions
- The query engine is intentionally simple and rule-based. It looks for columns like `Year`, `State`, `District`, `Crop`, `Production`, `Rainfall`.
- If your dataset uses different column names, the normalizer will try to map them; otherwise update `data_preprocessing.py`'s mapping logic.
- Every answer includes a citation to the CSV file used as the data source.

## Uploading to GitHub (example)
```bash
git init
git add .
git commit -m "Initial Project_Samarth prototype"
git branch -M main
git remote add origin https://github.com/PriyalMMandloi/Project_Samarth.git
git push -u origin main
```

## Next steps (optional improvements)
- Add robust NLP (use OpenAI / transformers) for better parsing.
- Implement live fetching from data.gov.in APIs for IMD and Agriculture.
- Add caching, authentication, and deploy on Streamlit Cloud / Heroku / Railway.
