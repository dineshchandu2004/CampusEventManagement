
import sqlite3, datetime, random, csv
from pathlib import Path

db_path = Path('data.db')
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Create tables (mirror of app models, simplified)
c.executescript('''
CREATE TABLE IF NOT EXISTS colleges (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY, college_id INTEGER NOT NULL, name TEXT NOT NULL, email TEXT NOT NULL, UNIQUE(college_id,email));
CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, college_id INTEGER NOT NULL, title TEXT NOT NULL, event_type TEXT NOT NULL, starts_at TEXT NOT NULL, ends_at TEXT NOT NULL, capacity INTEGER, UNIQUE(college_id,title,starts_at));
CREATE TABLE IF NOT EXISTS registrations (id INTEGER PRIMARY KEY, event_id INTEGER NOT NULL, student_id INTEGER NOT NULL, registered_at TEXT NOT NULL, UNIQUE(event_id, student_id));
CREATE TABLE IF NOT EXISTS attendance (id INTEGER PRIMARY KEY, event_id INTEGER NOT NULL, student_id INTEGER NOT NULL, checked_in_at TEXT NOT NULL, UNIQUE(event_id, student_id));
CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, event_id INTEGER NOT NULL, student_id INTEGER NOT NULL, rating INTEGER NOT NULL, comment TEXT, submitted_at TEXT NOT NULL, UNIQUE(event_id, student_id));
''')

# Seed colleges
c.execute("INSERT OR IGNORE INTO colleges (id, name) VALUES (1,'Alpha College')")
c.execute("INSERT OR IGNORE INTO colleges (id, name) VALUES (2,'Beta Institute')")

# Seed students
for college_id in (1,2):
    for i in range(1, 21):  # 20 students per college
        name = f"Student {college_id}-{i}"
        email = f"s{i}@college{college_id}.edu"
        c.execute("INSERT OR IGNORE INTO students (college_id,name,email) VALUES (?,?,?)", (college_id,name,email))

# Seed events
base_date = datetime.datetime(2025, 8, 1, 10, 0, 0)
types = ['Workshop','Fest','Seminar','Hackathon']
event_id = 1
for college_id in (1,2):
    for e in range(1, 6):  # 5 events per college
        starts = base_date + datetime.timedelta(days=7*e)
        ends = starts + datetime.timedelta(hours=4)
        title = f"Event {college_id}-{e}"
        etype = random.choice(types)
        cap = random.choice([None, 30, 50, 100])
        c.execute("INSERT OR IGNORE INTO events (id,college_id,title,event_type,starts_at,ends_at,capacity) VALUES (?,?,?,?,?,?,?)",
                  (event_id, college_id, title, etype, starts.isoformat(), ends.isoformat(), cap))
        event_id += 1

# Registrations & Attendance & Feedback
event_ids = [r[0] for r in c.execute("SELECT id FROM events").fetchall()]
for eid in event_ids:
    # choose random students from the same college
    college_id = 1 if eid <=5 else 2
    students = [r[0] for r in c.execute("SELECT id FROM students WHERE college_id=?", (college_id,)).fetchall()]
    regs = random.sample(students, k=random.randint(10, 18))
    for sid in regs:
        c.execute("INSERT OR IGNORE INTO registrations (event_id, student_id, registered_at) VALUES (?,?,?)",
                  (eid, sid, datetime.datetime.utcnow().isoformat()))
        # attendance: 70-90% of registrants check in
        if random.random() < 0.8:
            c.execute("INSERT OR IGNORE INTO attendance (event_id, student_id, checked_in_at) VALUES (?,?,?)",
                      (eid, sid, datetime.datetime.utcnow().isoformat()))
            if random.random() < 0.7:  # feedback from most attendees
                rating = random.randint(3,5)
                c.execute("INSERT OR IGNORE INTO feedback (event_id, student_id, rating, comment, submitted_at) VALUES (?,?,?,?,?)",
                          (eid, sid, rating, None, datetime.datetime.utcnow().isoformat()))

conn.commit()

# Generate CSV reports
def to_csv(rows, headers, path):
    import csv
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)

# Ensure reports directory exists
import os
os.makedirs('reports', exist_ok=True)

# Event Popularity
rows = conn.execute('''
SELECT e.id, e.title, e.event_type, COUNT(r.id) AS registrations
FROM events e
LEFT JOIN registrations r ON r.event_id = e.id
GROUP BY e.id
ORDER BY registrations DESC;
''').fetchall()
to_csv(rows, ['event_id','title','event_type','registrations'], 'reports/event_popularity.csv')

# Student Participation
rows = conn.execute('''
SELECT s.id, s.name, COUNT(a.id) AS events_attended
FROM students s
LEFT JOIN attendance a ON a.student_id = s.id
GROUP BY s.id
ORDER BY events_attended DESC;
''').fetchall()
to_csv(rows, ['student_id','name','events_attended'], 'reports/student_participation.csv')

# Top Active Students (Top 3 overall)
rows = conn.execute('''
SELECT s.id, s.name, COUNT(a.id) AS events_attended
FROM students s
JOIN attendance a ON a.student_id = s.id
GROUP BY s.id
ORDER BY events_attended DESC
LIMIT 3;
''').fetchall()
to_csv(rows, ['student_id','name','events_attended'], 'reports/top_active_students.csv')

# Example Event Metrics for first event
eid = conn.execute("SELECT id FROM events ORDER BY id LIMIT 1").fetchone()[0]
regs = conn.execute("SELECT COUNT(*) FROM registrations WHERE event_id=?", (eid,)).fetchone()[0]
atts = conn.execute("SELECT COUNT(*) FROM attendance WHERE event_id=?", (eid,)).fetchone()[0]
avg = conn.execute("SELECT AVG(rating) FROM feedback WHERE event_id=?", (eid,)).fetchone()[0]
with open('reports/event_metrics_example.txt','w') as f:
    f.write(f"event_id={eid}\nregistrations={regs}\nattendance={atts}\nattendance_pct={(atts/regs*100 if regs else 0):.2f}\navg_feedback={(avg if avg is not None else 'NA')}\n")

print("Seed complete. Reports generated in reports/")
