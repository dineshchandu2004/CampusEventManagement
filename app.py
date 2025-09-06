from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import UniqueConstraint, func
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---- Models ----
class College(db.Model):
    __tablename__ = 'colleges'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    name = db.Column(db.String, nullable=False)
    email = db.Column(db.String, nullable=False)
    __table_args__ = (UniqueConstraint('college_id', 'email', name='uq_student_email_per_college'),)

class Event(db.Model):
    __tablename__ = 'events'
    id = db.Column(db.Integer, primary_key=True)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    title = db.Column(db.String, nullable=False)
    event_type = db.Column(db.String, nullable=False)  # Workshop/Fest/Seminar/Hackathon
    starts_at = db.Column(db.DateTime, nullable=False)
    ends_at = db.Column(db.DateTime, nullable=False)
    capacity = db.Column(db.Integer, nullable=True)
    __table_args__ = (UniqueConstraint('college_id', 'title', 'starts_at', name='uq_event_per_college_time'),)

class Registration(db.Model):
    __tablename__ = 'registrations'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    __table_args__ = (UniqueConstraint('event_id', 'student_id', name='uq_registration_unique'),)

class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    checked_in_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    __table_args__ = (UniqueConstraint('event_id', 'student_id', name='uq_attendance_once'),)

class Feedback(db.Model):
    __tablename__ = 'feedback'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.String, nullable=True)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    __table_args__ = (UniqueConstraint('event_id', 'student_id', name='uq_feedback_once'),)

# ---- Helpers ----
def parse_dt(s):
    return datetime.fromisoformat(s)

def ok(data=None, code=200):
    return jsonify({"ok": True, "data": data}), code

def bad(msg, code=400):
    return jsonify({"ok": False, "error": msg}), code

# ---- Setup ----
@app.route('/init-db', methods=['POST'])
def init_db():
    db.create_all()
    return ok("initialized")

# ---- CRUD ----
@app.route('/colleges', methods=['POST'])
def create_college():
    payload = request.get_json() or {}
    name = payload.get('name')
    if not name:
        return bad("name required")
    c = College(name=name)
    db.session.add(c)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return bad(str(e))
    return ok({"id": c.id, "name": c.name}, 201)

@app.route('/students', methods=['POST'])
def create_student():
    p = request.get_json() or {}
    if not all(k in p for k in ('college_id','name','email')):
        return bad("college_id, name, email required")
    s = Student(college_id=p['college_id'], name=p['name'], email=p['email'])
    db.session.add(s)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return bad(str(e))
    return ok({"id": s.id}, 201)

@app.route('/events', methods=['POST'])
def create_event():
    p = request.get_json() or {}
    required = ('college_id','title','event_type','starts_at','ends_at')
    if not all(k in p for k in required):
        return bad(f"required: {required}")
    e = Event(
        college_id=p['college_id'],
        title=p['title'],
        event_type=p['event_type'],
        starts_at=parse_dt(p['starts_at']),
        ends_at=parse_dt(p['ends_at']),
        capacity=p.get('capacity')
    )
    db.session.add(e)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return bad(str(e))
    return ok({"id": e.id}, 201)

# ---- Actions ----
@app.route('/register', methods=['POST'])
def register():
    p = request.get_json() or {}
    if not all(k in p for k in ('event_id','student_id')):
        return bad("event_id, student_id required")
    # Optional: capacity constraint
    event = db.session.get(Event, p['event_id'])
    if not event:
        return bad("event not found", 404)
    if event.capacity is not None:
        reg_count = db.session.query(Registration).filter_by(event_id=event.id).count()
        if reg_count >= event.capacity:
            return bad("event capacity reached", 409)
    r = Registration(event_id=p['event_id'], student_id=p['student_id'])
    db.session.add(r)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return bad(str(e))
    return ok({"id": r.id}, 201)

@app.route('/attendance/checkin', methods=['POST'])
def checkin():
    p = request.get_json() or {}
    if not all(k in p for k in ('event_id','student_id')):
        return bad("event_id, student_id required")
    # Allow check-in only if registered
    reg = db.session.query(Registration).filter_by(event_id=p['event_id'], student_id=p['student_id']).first()
    if not reg:
        return bad("student not registered for event", 403)
    a = Attendance(event_id=p['event_id'], student_id=p['student_id'])
    db.session.add(a)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return bad(str(e))
    return ok({"id": a.id}, 201)

@app.route('/feedback', methods=['POST'])
def feedback():
    p = request.get_json() or {}
    if not all(k in p for k in ('event_id','student_id','rating')):
        return bad("event_id, student_id, rating required")
    if not (1 <= int(p['rating']) <= 5):
        return bad("rating must be 1-5")
    # Optional: require attendance before feedback
    attended = db.session.query(Attendance).filter_by(event_id=p['event_id'], student_id=p['student_id']).first()
    if not attended:
        return bad("feedback allowed only after attendance", 403)
    f = Feedback(event_id=p['event_id'], student_id=p['student_id'], rating=int(p['rating']), comment=p.get('comment'))
    db.session.add(f)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return bad(str(e))
    return ok({"id": f.id}, 201)

# ---- Reports ----
@app.route('/reports/event-popularity')
def report_event_popularity():
    college_id = request.args.get('college_id', type=int)
    event_type = request.args.get('event_type', type=str)
    q = db.session.query(
        Event.id, Event.title, Event.event_type,
        func.count(Registration.id).label('registrations')
    ).outerjoin(Registration, Registration.event_id == Event.id)
    if college_id:
        q = q.filter(Event.college_id == college_id)
    if event_type:
        q = q.filter(Event.event_type == event_type)
    q = q.group_by(Event.id).order_by(func.count(Registration.id).desc())
    rows = [{"event_id": eid, "title": title, "event_type": et, "registrations": regs} for eid, title, et, regs in q.all()]
    return ok(rows)

@app.route('/reports/event-metrics')
def report_event_metrics():
    event_id = request.args.get('event_id', type=int)
    if not event_id:
        return bad("event_id required")
    total_regs = db.session.query(func.count(Registration.id)).filter_by(event_id=event_id).scalar() or 0
    total_att = db.session.query(func.count(Attendance.id)).filter_by(event_id=event_id).scalar() or 0
    avg_rating = db.session.query(func.avg(Feedback.rating)).filter_by(event_id=event_id).scalar()
    metrics = {
        "event_id": event_id,
        "total_registrations": int(total_regs),
        "total_attendance": int(total_att),
        "attendance_percentage": (float(total_att)/float(total_regs)*100.0) if total_regs else 0.0,
        "average_feedback": float(avg_rating) if avg_rating is not None else None
    }
    return ok(metrics)

@app.route('/reports/student-participation')
def report_student_participation():
    college_id = request.args.get('college_id', type=int)
    q = db.session.query(
        Student.id, Student.name, func.count(Attendance.id).label('events_attended')
    ).join(Attendance, Attendance.student_id == Student.id, isouter=True)
    if college_id:
        q = q.filter(Student.college_id == college_id)
    q = q.group_by(Student.id).order_by(func.count(Attendance.id).desc())
    rows = [{"student_id": sid, "name": name, "events_attended": cnt} for sid, name, cnt in q.all()]
    return ok(rows)

@app.route('/reports/top-active-students')
def report_top_active_students():
    college_id = request.args.get('college_id', type=int)
    limit = request.args.get('limit', default=3, type=int)
    q = db.session.query(
        Student.id, Student.name, func.count(Attendance.id).label('events_attended')
    ).join(Attendance, Attendance.student_id == Student.id)
    if college_id:
        q = q.filter(Student.college_id == college_id)
    q = q.group_by(Student.id).order_by(func.count(Attendance.id).desc()).limit(limit)
    rows = [{"student_id": sid, "name": name, "events_attended": cnt} for sid, name, cnt in q.all()]
    return ok(rows)

# ---- Main ----
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
