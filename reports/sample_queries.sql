-- Event Popularity Report (registrations desc, optional type filter)
SELECT e.id, e.title, e.event_type, COUNT(r.id) AS registrations
FROM events e
LEFT JOIN registrations r ON r.event_id = e.id
WHERE (:event_type IS NULL OR e.event_type = :event_type)
  AND (:college_id IS NULL OR e.college_id = :college_id)
GROUP BY e.id
ORDER BY registrations DESC;

-- Student Participation Report (events attended per student)
SELECT s.id, s.name, COUNT(a.id) AS events_attended
FROM students s
LEFT JOIN attendance a ON a.student_id = s.id
WHERE (:college_id IS NULL OR s.college_id = :college_id)
GROUP BY s.id
ORDER BY events_attended DESC;

-- Event Metrics (attendance %, avg feedback)
SELECT
  (SELECT COUNT(*) FROM registrations r WHERE r.event_id = :event_id) AS total_registrations,
  (SELECT COUNT(*) FROM attendance a WHERE a.event_id = :event_id) AS total_attendance,
  (CASE WHEN (SELECT COUNT(*) FROM registrations r WHERE r.event_id = :event_id) = 0
        THEN 0 ELSE
        (SELECT 100.0 * COUNT(*) / (SELECT COUNT(*) FROM registrations r WHERE r.event_id = :event_id)
         FROM attendance a WHERE a.event_id = :event_id)
   END) AS attendance_percentage,
  (SELECT AVG(f.rating) FROM feedback f WHERE f.event_id = :event_id) AS average_feedback;
