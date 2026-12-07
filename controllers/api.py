from flask import Blueprint, request, session, jsonify
from repositories.database import connect
from services.progress import update_progress

bp = Blueprint('api', __name__)


def student_error():
    if not session.get('uid'):
        return jsonify(error='Authentication required'), 401
    if session.get('role') != 'student':
        return jsonify(error='Student access required'), 403
    return None


@bp.get('/api/courses')
def api_courses():
    with connect() as db:
        return jsonify([dict(r) for r in db.execute('select * from courses order by id')])


@bp.get('/api/courses/<int:cid>')
def api_course(cid):
    with connect() as db:
        row = db.execute('select * from courses where id=?', (cid,)).fetchone()
    return jsonify(dict(row)) if row else (jsonify(error='Course not found'), 404)


@bp.post('/api/enrollments')
def api_enroll():
    error = student_error()
    if error:
        return error
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or type(data.get('course_id')) is not int or data['course_id'] <= 0:
        return jsonify(error='A positive integer course_id is required'), 400
    cid = data['course_id']
    with connect() as db:
        course = db.execute('select id,price from courses where id=?', (cid,)).fetchone()
        if course is None:
            return jsonify(error='Course not found'), 404
        cur = db.execute('insert or ignore into enrollments(user,course,paid) values(?,?,?)', (session['uid'], cid, course['price']))
        created = bool(cur.rowcount)
    return jsonify(course_id=cid), 201 if created else 200


@bp.get('/api/enrollments')
def api_enrollments():
    error = student_error()
    if error:
        return error
    with connect() as db:
        for row in db.execute('select course from enrollments where user=?', (session['uid'],)).fetchall():
            update_progress(db, session['uid'], row['course'])
        return jsonify([dict(r) for r in db.execute('select * from enrollments where user=? order by course', (session['uid'],))])
