from flask import Blueprint, session, redirect, abort
from repositories.database import connect

bp = Blueprint('learning', __name__)

@bp.post('/enroll/<int:cid>')
def enroll(cid):
    if not session.get('uid'):
        return redirect('/login')
    if session.get('role') != 'student':
        abort(403)
    with connect() as db:
        course = db.execute('select id,price from courses where id=?', (cid,)).fetchone()
        if course is None:
            abort(404)
        db.execute('insert or ignore into enrollments(user,course,paid) values(?,?,?)', (session['uid'], cid, course['price']))
    return redirect('/course/' + str(cid))
