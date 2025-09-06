# Campus Event Reporting System

This is my prototype for the Webknot campus drive assignment. It handles events in colleges: staff can create events, students can register and check in, and then leave feedback. The system also gives back some reports like most popular events and most active students.

### Why I built it this way
- I used Flask with SQLite because it’s lightweight and easy to set up for a prototype.  
- I decided to keep one database for all colleges but added a `college_id` field to separate the data.  
- To keep things clean, I used database constraints so duplicates (like registering twice) don’t happen.  

### What it can do
- Add colleges, students, and events.  
- Let students register, check in on the event day, and give feedback.  
- Generate reports:
  - Event popularity (sorted by registrations).  
  - Student participation (how many events each student attended).  
  - Top 3 active students.  
  - Event metrics: registrations, attendance %, average feedback.  

### How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Optional: run `python scripts/seed_and_reports.py` to fill the database with sample data and generate CSV reports.

### Notes
- No authentication for now, I just focused on event reporting.  
- I added ASCII wireframes to show how a UI might look.  
- If I had more time, I’d add login, QR code check-in, and a nicer UI.  
