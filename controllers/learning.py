from flask import Blueprint, session, redirect, abort, render_template, request
import json
from repositories.database import connect
from services.progress import update_progress, PASS_SCORE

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

@bp.route('/module/<int:mid>', methods=['GET', 'POST'])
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
        quizzes = [(x, json.loads(x['content'])) for x in db.execute("select * from materials where module=? and kind='quiz' order by id", (mid,))]
        score = None
        if request.method == 'POST':
            if not quizzes:
                abort(400)
            answers = []
            for x, q in quizzes:
                selected = request.form.get(str(x['id']))
                if selected not in [str(i) for i in range(len(q['options']))]:
                    abort(400)
                answers.append({'question': q['question'], 'selected': q['options'][int(selected)], 'correct': q['options'][q['answer']], 'ok': int(selected) == q['answer']})
            score = round(100 * sum(a['ok'] for a in answers) / len(answers))
            db.execute('insert into quiz_history(user,module,score,answers) values(?,?,?,?)', (session['uid'],mid,score,json.dumps(answers,ensure_ascii=False)))
            db.execute('insert into attempts values(?,?,?) on conflict(user,module) do update set score=max(score,excluded.score)', (session['uid'],mid,score))
        progress = update_progress(db, session['uid'], m['course'])
    return render_template('module_0.html', m=m, mats=mats, quizzes=quizzes, score=score, progress=progress, pass_score=PASS_SCORE)

@bp.get('/certificate/<int:sid>')
def certificate(sid):
    if not session.get('uid'):
        return redirect('/login')
    if session.get('role') != 'student':
        abort(403)
    with connect() as db:
        c = db.execute('select u.name,c.title from certificates s join users u on u.id=s.user join courses c on c.id=s.course where s.id=? and s.user=?', (sid,session['uid'])).fetchone()
    if c is None:
        abort(404)
    return render_template('certificate_0.html', c=c)
