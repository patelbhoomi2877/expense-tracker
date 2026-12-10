# 💰 Expense Tracker

A full-stack web app to track daily expenses with user login, category-wise charts and CSV export.

## Features
- User registration & login (passwords hashed with Werkzeug)
- Add / delete expenses (per-user data, secured by session)
- Dashboard with total, monthly spend and category doughnut chart (Chart.js)
- Export all expenses to CSV
- REST API built with Flask, data stored in SQLite

## Tech Stack
| Layer | Technology |
|-------|-----------|
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Backend | Python, Flask (REST API) |
| Database | SQLite |

## How it works (Architecture)
Browser (HTML/JS) → `fetch()` → Flask REST API → SQLite database

## Run locally
```bash
git clone https://github.com/<your-username>/expense-tracker.git
cd expense-tracker
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/register | Create account |
| POST | /api/login | Login |
| POST | /api/logout | Logout |
| GET | /api/expenses | List expenses |
| POST | /api/expenses | Add expense |
| DELETE | /api/expenses/<id> | Delete expense |
| GET | /api/summary | Totals & category data |
| GET | /api/export | Download CSV |

## Future Improvements
- Edit expenses, monthly budget alerts, deploy on Render
"# expense-tracker" 
