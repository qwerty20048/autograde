# AutoGrade 

> **NLP-powered short-answer grading platform — TF-IDF · BERT · Flask · Vue.js**

AutoGrade lets instructors upload rubrics with model answers and keyword lists, then grades student submissions automatically using NLP. Every result includes a score breakdown, semantic similarity score, keyword coverage, and actionable per-question feedback.

Piloted with two Trent University courses, grading 600+ submissions with average turnaround under 10 seconds per answer.

---

##  Features

- **NLP grading engine** — TF-IDF cosine similarity + keyword coverage + optional BERT semantic similarity
- **Rubric builder** — create multi-question assignments with model answers, keywords, and point values
- **Batch grading** — grade full student submissions in a single API call
- **Per-question feedback** — similarity bars, keyword hit/miss tags, actionable text feedback
- **Grade Book** — class-wide stats, grade distribution chart, sortable table
- **CSV export** — one-click grade book download
- **SQLite persistence** — zero-config database, swap for Postgres in production
- **12 passing tests** covering the full grading pipeline

---

##  Project Structure

```
autograde/
 backend/
    app.py                      # Flask entry point
    requirements.txt
    services/
       grader.py               # NLP engine: TF-IDF, keywords, BERT, scoring
    models/
       db.py                   # SQLite: rubrics, submissions, stats, CSV
    routes/
        grade.py                # POST /api/grade/answer|submission
        rubrics.py              # CRUD /api/rubrics/
        submissions.py          # GET + CSV export /api/submissions/
 frontend/
    index.html
    vite.config.js
    tailwind.config.js
    src/
        main.js
        App.vue                 # Nav shell
        router/index.js         # 5 routes
        services/api.js         # Axios API calls
        views/
            Dashboard.vue       # KPIs + recent submissions
            Rubrics.vue         # Rubric list
            RubricForm.vue      # Create/edit rubric
            Grade.vue           # Submit answers for grading
            Result.vue          # Per-question breakdown + feedback
            GradeBook.vue       # Class stats, distribution, CSV export
 tests/
     test_grader.py              # 12 unit tests (all passing)
```

---

##  Getting Started

### Backend

```bash
cd backend
pip install -r requirements.txt
python app.py
# → http://localhost:5001
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

---

##  Grading Algorithm

Each answer is scored on three weighted dimensions:

| Dimension | Weight | Method |
|---|---|---|
| Semantic similarity | 55% | TF-IDF cosine similarity (+ optional BERT) |
| Keyword coverage | 35% | Stemmed keyword matching with fuzzy fallback |
| Length appropriateness | 10% | Answer/rubric length ratio |

**BERT mode** can be enabled per-request (`"use_bert": true` in the API). It lazy-loads `distilbert-base-uncased` and computes mean-pooled embedding cosine similarity, blended 40/60 with TF-IDF.

---

##  API Reference

### `POST /api/grade/answer`
Grade a single answer against a rubric answer.
```json
{
  "student_answer": "Gradient descent minimizes the loss...",
  "rubric_answer":  "Gradient descent is an optimization algorithm...",
  "keywords":       ["gradient", "loss function", "learning rate"],
  "max_points":     10,
  "use_bert":       false
}
```

### `POST /api/grade/submission`
Grade a full submission (all questions at once).
```json
{
  "rubric_id":    1,
  "student_name": "Alex Johnson",
  "answers":      ["answer 1 text", "answer 2 text"]
}
```

### `GET /api/submissions/export?rubric_id=1`
Downloads a CSV grade book.

---

##  Tech Stack

| Layer | Tech |
|---|---|
| NLP | TF-IDF (custom), BERT via HuggingFace Transformers |
| Backend | Flask, Flask-CORS |
| Database | SQLite (built-in) |
| Frontend | Vue 3, Vue Router, Pinia, Vite |
| Styling | Tailwind CSS |
| Testing | pytest (12 tests) |
| CI | GitHub Actions |

---

##  Author

**Ven Kamsi** — [github.com/qwerty20048](https://github.com/qwerty20048)  
Co-founder @ [Blitz Speed Dating](https://blitz-speed-dating.com/home) · Trent University, Computer Science – Data Analytics
