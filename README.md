# Smart Task Analyzer — Internship Assessment Solution

This mini-application is my implementation of the “Smart Task Analyzer” described in the internship technical assessment.  
It is designed to help users identify which tasks should be worked on first based on urgency, importance, effort, and dependencies.

---

## 🎯 Objective

The goal is to:
- Score tasks according to multiple real-world factors.
- Surface the highest priority tasks clearly.
- Show explanations for every decision the algorithm makes.
- Support different prioritization strategies (user choice).
- Keep the solution simple, clean, and well-structured.

This aligns directly with the problem statement. :contentReference[oaicite:1]{index=1}  

---

## 🏗 Project Structure

```
task-analyzer/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── task_analyzer/   # Django project
│   └── tasks/           # App with algorithm & API
│       ├── models.py
│       ├── scoring.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       └── tests.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── script.js
└── README.md
```

The backend handles algorithms & APIs.  
The frontend is intentionally simple: plain HTML + JS to demonstrate functionality, not design.

---

# ⚙️ Setup Instructions (Local)

### 1. Backend

```
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Backend URL:
```
http://127.0.0.1:8000
```

### 2. Frontend
Simply open:
```
frontend/index.html
```
Recommended: use VS Code extension **Live Server**.

---

# 🌐 API Endpoints

### 🔵 `POST /api/tasks/analyze/`
Scores all tasks and returns them sorted (descending).

Example Request:
```json
{
  "strategy": "smart_balance",
  "tasks": [
    {
      "title": "Fix login bug",
      "importance": 9,
      "estimated_hours": 3,
      "due_date": "2025-12-02",
      "dependencies": []
    }
  ]
}
```

Example Response:
```
{
  "strategy": "smart_balance",
  "tasks": [
    {
      "title": "...",
      "importance": 9,
      "score": 26.5,
      "priority_label": "High",
      "explanation": "Balanced importance, urgency..."
    }
  ]
}
```

---

### 🟢 `GET /api/tasks/suggest/?strategy=...&tasks=...`

Returns only the **top 3 tasks**, ranked by score with explanations.  
Tasks are encoded as query JSON (simple and stateless).

Example:
```
GET /api/tasks/suggest/?strategy=smart_balance&tasks=[...]
```

---

# 🧠 Priority Scoring Algorithm

The analyzer converts five business concepts into a numeric score:

### 🔥 1. Importance (User Input)
User-rated 1–10 scale.  
Higher → more impact → score multiplier.

### 🔥 2. Urgency (Based on Deadline)
- Tasks overdue get the strongest boost.
- Due within 48h treated as very high urgency.
- Gradual drop-off for distant deadlines.

This models real project pressure: “On fire” tasks first.

### 🔥 3. Effort (Estimated Hours)
- Small tasks get a **quick win bonus**.
- Large tasks incur a penalty.
- Encourages momentum and reduces blockers.

### 🔥 4. Dependencies (Task graph)
Tasks that unblock many others receive a boost:
> “Complete one → you unlock five”

Dependencies are treated as a directed graph.
Simple cycle detection is implemented using DFS:
- If a cycle exists → flagged in explanation
- Still scored → algorithm never crashes

### 🔥 5. Strategy Modes
User can intentionally change priorities.

| Strategy | Behavior |
|--------|---------|
| Fastest Wins | Optimizes low effort |
| High Impact | Importance is dominant |
| Deadline Driven | Urgency dominates |
| Smart Balance | Balanced across all factors |

---

# 🧪 Unit Tests (Requirement)
At least 3 tests are included:  
✔ urgency > non-urgency  
✔ high importance > low importance  
✔ dependency priority

Tests focus on algorithm reliability rather than endpoints.

Run:
```
python manage.py test
```

---

# 📦 Design Decisions

✔ **Stateless Backend**
No DB CRUD required — API receives tasks and returns answers.  
This makes the assessment focus on reasoning instead of forms or auth.

✔ **Scoring-first Architecture**
The assignment emphasizes algorithm design. :contentReference[oaicite:2]{index=2}  
So `scoring.py` is a standalone module — easy to test, debug, and iterate.

✔ **Plain Frontend**
Minimal UI.  
Purpose: verify algorithm → not UI engineering.

---

# 🛣️ Trade-offs

- Graph visualization and cycle highlighting could be improved.
- Persistent task storage was intentionally avoided to keep required scope.
- Weight values are explainable, not mathematically optimized — readable > complex.

---

# 🚀 Future Improvements

- Add user-adjustable weights for urgency vs impact.
- Integrate database CRUD (Postgres or SQLite).
- Add Eisenhower Matrix visualization.
- Use React for better task management UI.

---

# 🧑‍💻 Time Breakdown (Realistic)

| Task | Time |
|------|------|
| Algorithm Planning | 45–60 min |
| Django API & serializers | 45 min |
| Frontend JS integration | 30 min |
| Edge cases & cycle detection | 20 min |
| Unit tests | 20–30 min |
| Documentation | 20 min |

---

# 🙌 Closing Notes

I focused on:
- Solving the problem cleanly.
- Writing readable code.
- Handling edge cases.
- Explaining decisions clearly.

As suggested in the guidelines. :contentReference[oaicite:3]{index=3}  
This ensures code quality and strong reasoning over unnecessary features.

Thanks for reviewing!
