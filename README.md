# Multi-Agent Travel MVP

A fast MVP for a ChatGPT-like multi-agent travel planner using FastAPI, Streamlit, OpenAI, and Ollama.

## Features

- Chat-like travel assistant
- Best 5 travel + accommodation options
- Clean bullet-point output, no raw JSON for users
- Simulated booking stub
- Short itinerary based on dates and interests
- OpenAI or Ollama LLM provider
- Graceful fallback when the LLM is unavailable

## Project structure

```text
travel-agent-mvp-updated/
├── backend/
│   ├── app.py
│   ├── agents.py
│   ├── llm.py
│   ├── mock_tools.py
│   ├── schemas.py
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/
    ├── streamlit_app.py
    └── requirements.txt
```

## 1. Start the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app:app --reload
```

On Windows:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API docs:

```text
http://127.0.0.1:8000/docs
```

## 2. Start Ollama, optional local LLM

Install Ollama, then run:

```bash
ollama pull llama3.2:1b
ollama serve
```

If `ollama serve` says the address is already in use, Ollama is already running.

## 3. Start the Streamlit UI

```bash
cd frontend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

On Windows:

```bash
cd frontend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Frontend URL is usually:

```text
http://localhost:8501
```

## 4. OpenAI option

In `backend/.env`, set:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Then select `openai` in the Streamlit sidebar.

## Notes

This MVP uses simulated flight and accommodation data. No real booking, payment, or live availability check is performed.
