from flask import Blueprint, session, redirect, abort, render_template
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

@bp.get('/module/<int:mid>')
def module(mid):
    if not session.get('uid'):
        return redirect('/login')
    if session.get('role') != 'student':
        abort(403)
    with connect() as db:
        m = db.execute('select * from modules where id=?', (mid,)).fetchone()
        if m is None:
            abort(404)
        if not db.execute('select 1 from enrollments where user=? and course=?', (session['uid'], m['course'])).fetchone():
            abort(403)
        mats = db.execute("select * from materials where module=? and kind in ('text','video') order by id", (mid,)).fetchall()
    return render_template('module_0.html', m=m, mats=mats)
