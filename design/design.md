# Campus Event Reporting System – My Design Notes

### What this project is about
This is a simple system for handling events in colleges. The idea is that staff can create events (workshops, fests, hackathons, etc.) and students can register, check in on the day, and leave feedback afterwards. I also wanted a way to generate basic reports like which events were most popular and which students were most active.

---

### Assumptions I made
- All colleges share one database, but each record has a `college_id` so things don’t mix up.
- An event is unique within a college based on its title and start time.  
- Students are unique in their own college, based on email.  
- A student can only register for the same event once.  
- Attendance is allowed only if the student registered.  
- Feedback is allowed only if the student attended.  
- Feedback rating must be between 1 and 5.  

These rules are mostly enforced using unique constraints in the database so duplicates can’t slip in.

---

### Data model
I kept the tables simple:
- **Colleges** → who is using the platform.  
- **Students** → belong to a college.  
- **Events** → the things staff create.  
- **Registrations** → who signed up for what.  
- **Attendance** → who actually checked in.  
- **Feedback** → ratings and optional comments from students.  

So basically, students connect to events through registrations, attendance, and feedback.

---

### APIs
Here’s how I exposed actions in the system:

- Add college → `POST /colleges`  
- Add student → `POST /students`  
- Add event → `POST /events`  

- Register for event → `POST /register`  
- Check-in (attendance) → `POST /attendance/checkin`  
- Give feedback → `POST /feedback`  

- Event popularity → `GET /reports/event-popularity`  
- Event metrics → `GET /reports/event-metrics`  
- Student participation → `GET /reports/student-participation`  
- Top active students → `GET /reports/top-active-students`  

Every response is either `{ok:true, data:...}` or `{ok:false, error:"..."}`.

---

### Flow
1. Staff creates an event.  
2. Students register for it.  
3. On the event day, students check in.  
4. Afterwards, they leave feedback.  
5. Reports can be pulled anytime.  

The database stops people from registering twice, checking in twice, or giving multiple feedbacks.

---

### Reports
- **Event Popularity** → Count registrations per event, sort from most to least.  
- **Student Participation** → Count how many events each student attended.  
- **Top Active Students** → Quick leaderboard (default top 3).  
- **Event Metrics** → For one event: total registrations, total attendance, attendance %, average feedback.  

---

### Tech choices
- **Flask** → light and quick to set up.  
- **SQLite** → good enough for a prototype; would swap for Postgres in production.  
- **SQLAlchemy** → makes working with models easier.  
- **JSON APIs** → so testing is simple with Postman or curl.  

---

### If I had more time
- Add proper login for admins vs students.  
- Add an event status (draft/published/cancelled).  
- QR codes for check-in.  
- A proper UI instead of just APIs.  
- Indexes and optimizations if the dataset grows bigger.  

---

### Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py   # runs on http://localhost:8000

# Optional: seed data and generate CSV reports
python scripts/seed_and_reports.py
```

Use the `scripts/examples.http` file to try some example requests.
