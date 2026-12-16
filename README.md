# Summit & Mist — Travel Website + SQLite Backend

This package includes the full **Summit & Mist** website (`index.html`) and a lightweight **Python Flask + SQLite** backend (`server.py`) that stores traveler inquiries (`name`, `contact`, `destination`, `planned_when`, `intent`, `timestamp`, `visits`) in `leads.db`.

## Quick Start
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   python server.py
   ```
3. Open `http://localhost:5000` in your browser.
   - `GET /api/leads` returns all stored inquiries and total site visits.
   - `GET /api/leads/export.csv` downloads the database table as CSV.
