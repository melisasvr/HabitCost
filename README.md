# HabitCost 🌿

> **Small habits. Clear costs. Better choices.**

HabitCost is an open-source financial habit tracking platform that helps you understand the true annual cost in both money and time of your everyday routines. Built with a calm, empowering fintech aesthetic that focuses on potential gains, not guilt.

![HabitCost Dashboard](https://img.shields.io/badge/status-active-16a085?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10+-3776ab?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-black?style=flat-square&logo=flask)
![License](https://img.shields.io/badge/license-MIT-16a085?style=flat-square)

---

## ✨ Features

- **Light / Dark mode toggle** — Single-page UI with a smooth theme switch; preference saved to localStorage
- **Live API data** — Frontend fetches from Flask/SQLAlchemy on load; static fallback if the API is unreachable
- **Animated bar charts** — Cost and time visualized per habit with smooth CSS transitions
- **What If? planner** — Drag a slider to see projected savings over 1, 5, and 10 years, powered by `/api/whatif.`
- **Full CRUD API** — Create, read, update, and delete habits via REST
- **Input validation** — Marshmallow schemas on every endpoint
- **Graceful fallback** — Frontend falls back to built-in data if the API is unreachable
- **CORS-enabled** — Ready for a decoupled frontend or mobile client
- **Health check endpoint** — `/api/health` for uptime monitoring and deployment probes

---

## 🗂 Project Structure

```
HabitCost/
├── app.py              # Flask app factory — routes, error handlers, CORS, DB init
├── models.py           # SQLAlchemy Habit model + seed data
├── schemas.py          # Marshmallow validation schemas
├── .env.example        # Environment variable template
├── habitcost.db        # SQLite database (auto-created on first run)
├── static/
│   └── index.html      # Single-page frontend (pure HTML, CSS variables, vanilla JS)
└── README.md
```

> ⚠️ **Important:** `index.html` must live inside the `static/` subfolder. Flask serves it from there when you visit `http://localhost:5050`.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- pip

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/your-username/habitcost.git
cd habitcost
```

**2. Install dependencies**

```bash
pip install flask flask-sqlalchemy flask-cors python-dotenv marshmallow
```

**3. Configure environment**

```bash
# macOS / Linux
cp .env.example .env

# Windows (PowerShell)
copy .env.example .env
```

Edit `.env` with your values.

**4. Run the development server**

```bash
python app.py
```

**5. Place the frontend file correctly**

Make sure `index.html` is inside a `static` subfolder:

```
# macOS / Linux
mkdir -p static && mv index.html static/

# Windows (PowerShell)
mkdir static; move index.html static\index.html
```

**6. Open in your browser**

```
http://localhost:5050
```

The database is created automatically on first run and seeded with 9 default habits.

---

## 🔌 API Reference

All endpoints return JSON. Errors follow the format `{ "error": "...", "detail": "..." }`.

### Habits

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/habits` | List all habits with summary totals |
| `GET` | `/api/habits?category=Food` | Filter by category |
| `GET` | `/api/habits?primary=true` | Filter by primary/secondary |
| `GET` | `/api/habits/<id>` | Get a single habit |
| `POST` | `/api/habits` | Create a new habit |
| `PUT` | `/api/habits/<id>` | Update a habit (full or partial) |
| `DELETE` | `/api/habits/<id>` | Delete a habit |

### Insights

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/summary` | Aggregate totals across all habits |
| `GET` | `/api/insights/monthly` | Monthly cost/hours breakdown |
| `GET` | `/api/whatif?habit=coffee&reduction=0.5` | Scenario savings calculator |
| `GET` | `/api/health` | Liveness probe — returns DB status and timestamp |

### Example: Create a Habit

```bash
curl -X POST http://localhost:5050/api/habits \
  -H "Content-Type: application/json" \
  -d '{
    "slug": "gym",
    "label": "Gym Membership",
    "icon": "🏋️",
    "cost": 600,
    "hours": 52,
    "category": "Health",
    "is_primary": true,
    "cta": "Pause 2 months → Save $100."
  }'
```

### Example: What If?

```bash
curl "http://localhost:5050/api/whatif?habit=coffee&reduction=0.5"
```

```json
{
  "habit": "Daily Coffee",
  "slug": "coffee",
  "reduction_pct": 50,
  "saved_cost": 780.0,
  "saved_hours": 65.0,
  "five_year_value": 3900.0,
  "ten_year_value": 7800.0
}
```

---

## ⚙️ Configuration

Copy `.env.example` to `.env` and set the following variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `dev-secret-change-me` | Flask session secret — **change in production** |
| `DATABASE_URL` | `sqlite:///habitcost.db` | SQLAlchemy database URI |
| `FLASK_DEBUG` | `True` | Enable debug mode |
| `PORT` | `5050` | Port to listen on |

### Production Database

Swap SQLite for PostgreSQL by updating `DATABASE_URL`:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/habitcost
```

Install the driver: `pip install psycopg2-binary`

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, Flask, Flask-SQLAlchemy |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Validation | Marshmallow |
| CORS | Flask-CORS |
| Config | python-dotenv |
| Frontend | Pure HTML5, CSS custom properties (no framework), vanilla JavaScript |
| Fonts | DM Serif Display, DM Sans (Google Fonts) |
| Production | Gunicorn |

---

## 🏭 Production Deployment

**Using Gunicorn:**

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5050 "app:create_app()"
```

**Environment checklist before deploying:**

- [ ] Set a strong `SECRET_KEY.`
- [ ] Set `FLASK_DEBUG=False`
- [ ] Point `DATABASE_URL` to a production database
- [ ] Run behind a reverse proxy (nginx / Caddy)
- [ ] Enable HTTPS

---

## 🤝 Contributing

Contributions are warmly welcome! Here's how to get involved:

### 1. Fork & Clone

```bash
git clone https://github.com/your-username/habitcost.git
cd habitcost
```

### 2. Create a Branch

Use a descriptive branch name:

```bash
git checkout -b feature/monthly-trends-chart
git checkout -b fix/whatif-rounding-edge-case
git checkout -b docs/api-usage-examples
```

### 3. Make Your Changes

- Follow the existing code style (PEP 8 for Python)
- Add or update validation schemas for any new fields
- Keep frontend changes in `static/index.html`
- Test your endpoint changes manually with `curl` or Postman

### 4. Commit with a Clear Message

```bash
git commit -m "feat: add monthly trends endpoint with category breakdown."
git commit -m "fix: clamp whatif reduction to 0–100% range."
git commit -m "docs: add PostgreSQL setup instructions to README."
```

### 5. Open a Pull Request

Push your branch and open a PR against `main`. Please include:

- A brief description of what you changed and why
- Any new API endpoints or UI behaviour
- Screenshots for visual changes

### 6. Code Review

A maintainer will review your PR within a few days. Please be responsive to feedback — we aim to keep reviews constructive and kind.

---

### Ideas for Contributions

Looking for somewhere to start? Here are some good first issues:

- Add user authentication with Flask-Login or JWT
- Build a `/api/insights/yearly` endpoint comparing year-over-year spending
- Add CSV export (`GET /api/export/csv`)
- Write unit tests with `pytest` and `pytest-flask`
- Add a monthly budget goal field to the `Habit` model
- Add a favicon and Open Graph meta tags for social sharing
- Improve mobile layout and touch interactions

---

### Code of Conduct

Please be respectful and constructive. We follow the [Contributor Covenant](https://www.contributor-covenant.org/) code of conduct. Harassment of any kind will not be tolerated.

---

## 📄 License

```
MIT License

Copyright (c) 2025 HabitCost Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including, without limitation, the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES, OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT, OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Built with care · MIT Licensed · Open to contributors
</p>
