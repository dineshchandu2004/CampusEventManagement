# Campus Event Reporting System (README Template)

### 1. What this project is about
I built this project for the Webknot campus drive assignment. The goal is to manage college events where staff can create events and students can register, check in, and leave feedback.

👉 Write in your own words why this system exists — for example: “I wanted to show how events can be tracked easily with reports.”

---

### 2. Why I chose this approach
- I picked Flask because ______.
- I used SQLite because ______.
- I kept one database for all colleges but separated data using a `college_id` because ______.
- I used database constraints to block duplicates because ______.

Fill these with your own reasons.

---

### 3. What it can do
- Staff can add events (workshops, fests, hackathons, etc.).
- Students can register, check in, and give feedback.
- The system can generate reports like:
  - Event popularity
  - Student participation
  - Top active students
  - Attendance percentage and average feedback

👉 Add one or two sentences about what you tested and saw when you ran it.

---

### 4. How to run it
Steps I used on my computer:
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Server runs on: `http://localhost:8000`

Optional: seed the database and generate CSV reports:
```bash
python scripts/seed_and_reports.py
```

👉 Explain in your own words how you ran it and how you checked reports.

---

### 5. Reports and outputs
- CSVs get generated in the `reports/` folder.
- Add screenshots of these CSVs to your submission.

👉 Write what you saw in your test (e.g., “Event 2 had the highest registrations”).

---

### 6. Things I would improve if I had more time
- Add login for admins/students.
- Add QR code check-in.
- Build a simple UI instead of just APIs.
- Add more filters to reports.

👉 Add your own ideas here.

---

⚠️ Important: Rewrite this README in your own words before submission. This file is only a template to guide you.
