from flask import Blueprint, request, session, redirect, jsonify, render_template, abort
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3,json
from repositories.database import connect
from services.access import role,owned
from services.learning import bus
from patterns import *
bp=Blueprint("learning",__name__)

@bp.post('/enroll/<int:cid>')
def enroll(cid):
    role('student')
    with connect() as db: db.execute('insert or ignore into enrollments(user,course,paid) select ?,id,price from courses where id=?',(session['uid'],cid))
    return redirect('/course/'+str(cid))

@bp.route('/module/<int:mid>',methods=['GET','POST'])
def module(mid):
    role('student')
    with connect() as db:
        m=db.execute('select * from modules where id=?',(mid,)).fetchone()
        if not m or not db.execute('select 1 from enrollments where user=? and course=?',(session['uid'],m['course'])).fetchone(): abort(403)
        mats=db.execute('select * from materials where module=?',(mid,)).fetchall(); quizzes=[(x,json.loads(x['content'])) for x in mats if x['kind']=='quiz']; score=None
        if request.method=='POST' and quizzes:
            answers=[]
            for x,q in quizzes:
                selected=request.form.get(str(x['id']))
                if selected not in [str(i) for i in range(len(q['options']))]: abort(400)
                answers.append({'question':q['question'],'selected':q['options'][int(selected)],'correct':q['options'][q['answer']],'ok':int(selected)==q['answer']})
            score=round(100*sum(a['ok'] for a in answers)/len(answers))
            db.execute('insert into quiz_history(user,module,score,answers) values(?,?,?,?)',(session['uid'],mid,score,json.dumps(answers,ensure_ascii=False)))
            db.execute('insert into attempts values(?,?,?) on conflict(user,module) do update set score=max(score,excluded.score)',(session['uid'],mid,score))
            bus.publish(db,session['uid'],m['course'])
    return render_template('module_0.html',m=m,mats=mats,quizzes=quizzes,score=score)

@bp.route('/certificate/<int:sid>')
def certificate(sid):
    role('student')
    with connect() as db: c=db.execute('select u.name,c.title from certificates s join users u on u.id=s.user join courses c on c.id=s.course where s.id=? and s.user=?',(sid,session['uid'])).fetchone()
    if not c: abort(404)
    return render_template('certificate_0.html',c=c)
