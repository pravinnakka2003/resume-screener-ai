# AeroScreen AI: Smart Document Parser & Resume Screener

AeroScreen AI is a production-grade, single-page application (SPA) recruiting dashboard designed to help HR teams and hiring managers streamline their pipelines. The application extracts structured candidate information from unstructured documents (PDF, DOCX, TXT) and screens them against job requirements.

It employs **SpaCy Named Entity Recognition (NER)**, **Regular Expressions**, **TF-IDF & Cosine Similarity vector matching**, and **Google Gemini LLM** prompts to build parsed profiles, candidate match metrics, and SWOT insights.

---

## 🌟 Key Features

- **Batch Resume Processing:** Drag and drop multiple resume files in parallel. The front-end manages a real-time upload queue and logs processing statuses.
- **NLP Document Parser:** Extracts contact cards (emails, phone numbers, links like GitHub/LinkedIn), candidate names (SpaCy NER), education backgrounds, and experience periods.
- **Weighted Fit Scoring:** Computes a composite fit score based on:
  - **Skills Match (40%):** Direct alignment between parsed resume skills and job requirements.
  - **Experience Fit (30%):** Compares parsed work years against minimum requirements.
  - **Semantic Context Similarity (30%):** Measures text similarity using TF-IDF and Cosine vector similarity.
- **AI-Powered Screening (Gemini API):** Performs candidate summarization, SWOT analysis (identifying key strengths and gap areas), and designs personalized interview questions.
- **Dynamic Recruiter Dashboard:**
  - Save and load different Job Descriptions.
  - Sort, search, and filter candidate listings by match scores.
  - Check checkboxes to compile a side-by-side comparative candidate matrix.
  - Slide-over profiles showing detailed score breakdowns and color-coded skill clouds.
- **Offline Fallback Mode:** The app functions out-of-the-box in a **Demo Mode** using rule-based local heuristics if a Gemini API Key is not configured.

---

## 🛠️ Architecture & Tech Stack

```mermaid
graph TD
    User([HR Recruiter]) <--> Frontend[Frontend SPA: HTML5, CSS Glassmorphism, JS]
    Frontend <--> FastAPI[FastAPI REST Backend]
    FastAPI --> ParserService[Document Parser Service]
    FastAPI --> MatcherService[Semantic Matcher Engine]
    FastAPI --> LLMService[Gemini API Service]
    
    subgraph ParserService
        pdfplumber[pdfplumber: PDF Extraction]
        python-docx[python-docx: DOCX Extraction]
        spacy_ner[SpaCy NER: Name, Locations]
        regex[Regex Engine: Contact, Links]
    end

    subgraph MatcherService
        tfidf[TF-IDF & Cosine Similarity]
        skill_match[Skill Phrase Matcher]
    end

    subgraph LLMService
        gemini[google-generativeai: Gemini 1.5 Flash]
        fallback[Local Heuristics SWOT fallback]
    end
```

### Backend:
- **FastAPI:** High-performance REST API gateway.
- **SpaCy (`en_core_web_sm`):** Natural Language Processing and Named Entity Recognition.
- **pdfplumber:** Text extraction from PDF documents, preserving layouts and columns.
- **python-docx:** Reading structured DOCX files.
- **scikit-learn:** Vectorizing documents with TF-IDF and computing Cosine Similarity.
- **google-generativeai:** Interfacing with Google Gemini models.

### Frontend:
- **HTML5:** Semantic architecture.
- **Vanilla CSS:** Premium obsidian dark-mode interface featuring glassmorphism cards, interactive grids, smooth drawers, progress lines, and responsive grids.
- **JavaScript (ES6):** State manager handling async chunk uploads, sidebar configurations, comparisons, and modal sliders.

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have **Python 3.10+** installed.

### 2. Clone and Setup
1. Inside the root directory, create a virtual environment and activate it:
   ```powershell
   # Windows
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
2. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Pre-download the SpaCy NLP package:
   ```bash
   python -m spacy download en_core_web_sm
   ```

### 3. Configure API Keys (Optional)
Copy `.env.example` to `.env` and configure your Google Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
SPACY_MODEL=en_core_web_sm
DEBUG=True
```
*Note: If `GEMINI_API_KEY` is left blank, the application will automatically run in local Heuristic Demo Mode, generating rule-based summaries and questions without calling the Gemini API.*

### 4. Run the Server
Launch the FastAPI server with reload enabled:
```bash
python -m uvicorn backend.app.main:app --reload
```
Open your browser and navigate to:
- **Application Dashboard:** `http://127.0.0.1:8000`
- **Swagger API Docs:** `http://127.0.0.1:8000/docs`

---

## 🧪 Testing & Verification

### 1. Generating Mock Resumes
To generate mock candidate resumes (DOCX/TXT) with varying skill levels to test the application, run:
```bash
python backend/tests/generate_mock_resumes.py
```
This will create sample resumes in `data/test_resumes/` that you can drag and drop directly onto the upload zone.

### 2. Running Automated Unit Tests
Run the test suite verifying parser regexes, experience math, and matching metrics:
```bash
# Windows
$env:PYTHONPATH="."
.venv\Scripts\pytest backend/tests/
```

---

## 📂 Project Structure

```text
c:\Users\prata\resume/
│
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application entrypoint
│   │   ├── config.py               # Config Loader (Pydantic Settings)
│   │   ├── api/
│   │   │   └── endpoints.py        # REST API Routes
│   │   ├── services/
│   │   │   ├── parser.py           # Text loader & entity parser (SpaCy + Regex)
│   │   │   ├── matcher.py          # TF-IDF similarity & weighted score matcher
│   │   │   └── llm.py              # Gemini LLM integration with fallback heuristics
│   │   └── models/
│   │       └── schemas.py          # Data schemas & API parameters
│   └── tests/
│       ├── test_parser.py          # Regex & experience unit tests
│       ├── test_matcher.py         # Scoring & TF-IDF similarity tests
│       └── generate_mock_resumes.py# Test files generator
│
├── frontend/
│   ├── index.html                  # Recruiter UI structure
│   ├── css/
│   │   └── styles.css              # Custom styling system
│   └── js/
│       └── app.js                  # Frontend state controller & visual widgets
│
├── data/                           # Uploaded documents and JSON database storage
├── requirements.txt                # System requirements
├── .env.example                    # Env template
└── README.md                       # Documentation
```

---

## 📈 Match Scoring Algorithm Details

The composite **Match Score** is calculated as follows:

$$Score = (Skills \times 0.40) + (Experience \times 0.30) + (SemanticSimilarity \times 0.30)$$

1. **Skills Match:** Evaluates how many of the required skills listed in the job requirements are present in the candidate's parsed skills set.
2. **Experience Fit:** Calculates candidate years against minimum years requirements. Scores are capped at 100%.
3. **Semantic Similarity:** Computes the cosine angle between the parsed resume text and the full JD description using TF-IDF representation, catching overall context overlap.
