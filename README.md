# 📊 Feedback Analyzer

AI-powered customer feedback analysis tool that uses **Google Gemini** to detect sentiment, score, and theme from reviews — with batch processing and a sleek dark-themed dashboard.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-4285F4?logo=google&logoColor=white)

---

## ✨ Features

- **Batch Analysis** — Analyze multiple reviews at once (one per line)
- **AI-Powered** — Uses Google Gemini to classify sentiment, assign a score (1–5), and extract the main theme
- **Summary Dashboard** — See positive/negative/neutral counts, average score, and top themes at a glance
- **Save Report** — Review results before saving to the database with a single click
- **Persistent History** — All saved reports are stored in SQLite and displayed in the UI
- **Dark Glassmorphism UI** — A premium, modern interface built with custom CSS

---

## 🏗️ Tech Stack

| Layer      | Technology                      |
|------------|---------------------------------|
| Backend    | FastAPI + Google Gemini API     |
| Frontend   | Streamlit (custom CSS)          |
| Database   | SQLite                          |
| AI Model   | `gemini-3.5-flash`              |
| Language   | Python 3.12+                    |

---

## 📂 Project Structure

```
Project_Feedback_Analyzer/
├── api.py              # FastAPI backend — /analyze endpoint
├── app.py              # Streamlit frontend — dashboard UI
├── database.py         # SQLite database layer (CRUD operations)
├── main.py             # Entry point (placeholder)
├── pyproject.toml      # Project metadata & dependencies
├── .env                # API key (not committed)
├── .gitignore
├── .streamlit/
│   └── config.toml     # Streamlit dark theme configuration
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** (recommended) or pip
- **Google Gemini API key** — get one from [Google AI Studio](https://aistudio.google.com/apikey)

### 1. Clone the repository

```bash
git clone https://github.com/sarmad1999/Project_Feedback_Analyzer.git
cd Project_Feedback_Analyzer
```

### 2. Set up the environment

Using **uv** (recommended):

```bash
uv sync
```

Or using **pip**:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -e .
```

### 3. Configure the API key

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key_here
```

### 4. Start the FastAPI backend

```bash
uvicorn api:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### 5. Start the Streamlit frontend

In a separate terminal:

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## 📖 Usage

1. **Enter reviews** — Paste one or more reviews into the text area (one per line)
2. **Click "Analyze Feedback"** — The app sends each review to the Gemini AI for analysis
3. **View results** — See the summary dashboard (sentiment breakdown, average score, top themes) and individual review results
4. **Save to database** — Click **"Save Report"** to persist the results to SQLite
5. **View history** — Previously saved reports appear at the bottom of the page

---

## 🔌 API Reference

### `POST /analyze`

Analyze a single review.

**Request Body:**

```json
{
  "text": "The product quality is amazing but delivery was slow."
}
```

**Response:**

```json
{
  "label": "positive",
  "score": 4,
  "theme": "quality"
}
```

| Field   | Type   | Description                                |
|---------|--------|--------------------------------------------|
| `label` | string | `positive`, `negative`, or `neutral`       |
| `score` | int    | Rating from 1 (worst) to 5 (best)          |
| `theme` | string | Main topic (e.g., delivery, price, quality) |

---

## 🛠️ Configuration

### Streamlit Theme

The dark theme is configured in `.streamlit/config.toml`:

```toml
[theme]
base = "dark"
primaryColor = "#7c3aed"
backgroundColor = "#0f0c29"
secondaryBackgroundColor = "#1a1a3e"
textColor = "#e2e8f0"
font = "sans serif"
```

---

## 📝 License

This project is open source and available under the [MIT License](LICENSE).
