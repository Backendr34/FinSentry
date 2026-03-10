# IntelliCredit – AI Powered Corporate Credit Appraisal Engine

> A full-stack fintech application that automates corporate credit risk analysis using AI, ML, and real financial document parsing.

## 🚀 Quick Start

### Prerequisites
- **Node.js** ≥ 18 (for frontend)
- **Python** ≥ 3.10 (for backend)
- **Tesseract OCR** optional – for scanned PDFs ([Download](https://github.com/UB-Mannheim/tesseract/wiki))
- **PostgreSQL** optional – SQLite used by default

---

## 📁 Project Structure

```
Hackathon 2/
├── frontend/         # Vite + React + TailwindCSS + ShadCN
│   └── src/
│       ├── pages/    # 5 main pages
│       ├── components/
│       └── lib/      # API client + utils
│
└── backend/          # Python FastAPI
    ├── api/routes/   # 6 REST endpoints
    ├── services/     # AI pipeline modules
    ├── ml/           # XGBoost model
    └── models/       # Pydantic schemas
```

---

## ⚙️ Backend Setup

```bash
cd backend

# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
copy .env.example .env
# Edit .env and add your OPENAI_API_KEY (optional but recommended)

# 4. Train the ML model (run once)
python ml/train_model.py

# 5. Start the API server
uvicorn main:app --reload --port 8000
```

✅ API docs: http://localhost:8000/docs

---

## 🎨 Frontend Setup

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Start dev server
npm run dev
```

✅ Open: http://localhost:5173

---

## 🔑 Environment Variables (.env)

| Variable         | Description                              | Default |
|-----------------|------------------------------------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for LLM features          | *(required for AI features)* |
| `OPENAI_MODEL`   | Model name                               | `gpt-4o-mini` |
| `USE_SQLITE`     | Use SQLite instead of PostgreSQL         | `true` |
| `DATABASE_URL`   | PostgreSQL connection string             | — |
| `TESSERACT_PATH` | Path to tesseract binary                 | `tesseract` |

---

## 🧠 AI Features Without OpenAI Key

The app works **without an OpenAI API key** — all AI features have intelligent fallbacks:

| Feature             | With API Key       | Without API Key            |
|--------------------|--------------------|----------------------------|
| Document Extraction | GPT-4 structured   | Regex rule-based extractor |
| Research Agent      | GPT-4 summaries    | Raw web scrape + heuristics |
| Sentiment Analysis  | GPT-4 classification | Keyword counting           |

---

## 📊 API Endpoints

| Method | Endpoint                     | Description              |
|--------|------------------------------|--------------------------|
| POST   | `/api/upload`                | Upload PDF document      |
| POST   | `/api/analyze/{doc_id}`      | Extract structured data  |
| POST   | `/api/research`              | Run AI research agent    |
| POST   | `/api/score`                 | Calculate credit score   |
| POST   | `/api/loan/recommend`        | Get loan recommendation  |
| POST   | `/api/cam/generate`          | Generate CAM PDF         |
| GET    | `/api/cam/download/{id}`     | Download CAM PDF         |

---

## 🏗️ Architecture

```
Frontend (Vite/React)
    ↓ REST API
FastAPI Backend
    ├── Document Ingestor (PyMuPDF + Tesseract + LangChain)
    ├── AI Research Agent (LangChain + BeautifulSoup + OpenAI)
    ├── Risk Scorer (Five Cs rules + XGBoost ML)
    ├── Loan Recommender (Rule-based engine)
    └── CAM Generator (ReportLab PDF)
```

---

## 🖥️ Pages

| Route       | Page                   | Description                           |
|------------|------------------------|---------------------------------------|
| `/`         | Document Upload         | Drag & drop PDF with progress stages  |
| `/dashboard`| Risk Dashboard          | Charts, metrics, credit score ring    |
| `/research` | Research Insights       | AI web research intelligence          |
| `/score`    | Risk Score Visualization| Animated gauge, Five Cs radar, loan  |
| `/cam`      | CAM Download            | Generate & download PDF memo          |

---

## 🛠️ Tech Stack

| Layer      | Technology                                    |
|-----------|-----------------------------------------------|
| Frontend  | Vite, React 18, TypeScript, TailwindCSS, Chart.js |
| Backend   | Python 3.10+, FastAPI, Uvicorn               |
| AI        | LangChain, OpenAI GPT-4o-mini                 |
| OCR       | PyMuPDF, Tesseract                            |
| Scraping  | BeautifulSoup4, Requests, DuckDuckGo          |
| ML        | XGBoost, Scikit-learn, Pandas, NumPy          |
| PDF       | ReportLab                                     |
| Database  | SQLite (dev) / PostgreSQL (prod)              |
