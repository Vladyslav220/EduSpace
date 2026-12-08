from flask import Blueprint, request, session, redirect, jsonify, render_template, abort
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3,json
from repositories.database import connect
from services.access import role,owned
from services.learning import bus
from patterns import *
bp=Blueprint("management",__name__)

@bp.route('/dashboard')
def dashboard():
    role('student','teacher','admin'); uid=session['uid']
    with connect() as db:
        if session['role']=='student':
            rows=db.execute('select c.*,e.progress from enrollments e join courses c on c.id=e.course where e.user=?',(uid,)).fetchall(); rec=CategoryStrategy().recommend(db,uid) or PopularStrategy().recommend(db,uid); cert=db.execute('select s.id,c.title from certificates s join courses c on c.id=s.course where s.user=?',(uid,)).fetchall()
            return render_template('dashboard_1.html',rows=rows,rec=rec,cert=cert)
        rows=db.execute('select c.*,count(e.user) students,coalesce(sum(e.paid),0) revenue,coalesce(avg(e.progress),0) progress from courses c left join enrollments e on e.course=c.id where ?="admin" or c.teacher=? group by c.id order by students desc',(session['role'],uid)).fetchall(); users=db.execute('select id,name,email,role from users').fetchall() if session['role']=='admin' else []
        journal=[]
        for course in rows:
            modules=db.execute("select m.id,m.title from modules m where m.course=? and exists(select 1 from materials where module=m.id and kind='quiz') order by m.id",(course['id'],)).fetchall()
            students=db.execute('select u.id,u.name,u.email,e.progress from enrollments e join users u on u.id=e.user where e.course=? order by u.name,u.id',(course['id'],)).fetchall()
            entries=[]
            for student in students:
                tests=[]
                for m in modules:
                    best=db.execute('select score from attempts where user=? and module=?',(student['id'],m['id'])).fetchone()
                    history=[dict(h,details=json.loads(h['answers'])) for h in db.execute('select * from quiz_history where user=? and module=? order by id desc',(student['id'],m['id']))]
                    tests.append(dict(title=m['title'],score=best['score'] if best else None,history=history))
                scores=[t['score'] for t in tests if t['score'] is not None]
                entries.append(dict(student=dict(student),tests=tests,done=sum(x>=70 for x in scores),total=len(tests),average=round(sum(scores)/len(scores),1) if scores else None))
            journal.append(dict(course=dict(course),entries=entries))
    return render_template('dashboard_0.html',rows=rows,users=users,journal=journal)

@bp.route('/create',methods=['GET','POST'])
def create():
    role('teacher','admin')
    if request.method=='POST':
        f=request.form; q=json.dumps({'question':f['question'],'options':[f['correct'],f['wrong']],'answer':0},ensure_ascii=False); mats=[TextCreator().create('Матеріал',f['material']),QuizCreator().create('Тест',q)]
        if f['video']: mats.append(VideoCreator().create('Відеолекція',f['video']))
        with connect() as db: cid=CourseBuilder().details(title=f['title'],category=f['category'],level=f['level'],description=f['description'],price=max(0,int(f['price'])),teacher=session['uid']).add_module(f['module'],mats).build(db)
        return redirect('/edit/'+str(cid))
    return render_template('create_0.html')

@bp.route('/edit/<int:cid>',methods=['GET','POST'])
def edit(cid):
    with connect() as db:
        c=owned(db,cid)
        if request.method=='POST':
            f=request.form; action=f.get('action','course')
            if action=='course':
                db.execute('update courses set title=?,description=?,price=?,category=?,level=? where id=?',(f['title'],f['description'],max(0,int(f['price'])),f['category'],f['level'],cid))
            elif action=='add_module':
                db.execute('insert into modules(course,title) values(?,?)',(cid,f['title']))
            else:
                mid=f.get('mid',type=int)
                if not db.execute('select 1 from modules where id=? and course=?',(mid,cid)).fetchone(): abort(404)
                if action=='rename_module':
                    db.execute('update modules set title=? where id=?',(f['title'],mid))
                elif action=='delete_module':
                    db.execute('delete from quiz_history where module=?',(mid,))
                    db.execute('delete from attempts where module=?',(mid,))
                    db.execute('delete from materials where module=?',(mid,))
                    db.execute('delete from modules where id=?',(mid,))
                elif action in ('add_material','edit_material','delete_material'):
                    material_id=f.get('material_id',type=int)
                    if action!='add_material' and not db.execute('select 1 from materials where id=? and module=?',(material_id,mid)).fetchone(): abort(404)
                    if action=='delete_material':
                        db.execute('delete from materials where id=?',(material_id,))
                    else:
                        kind=f['kind']; title=f['title']
                        if kind=='quiz':
                            options=[x.strip() for x in f['options'].splitlines() if x.strip()]
                            answer=f.get('answer',type=int)
                            if len(options)<2 or len(set(options))!=len(options) or answer is None or not 1<=answer<=len(options): abort(400,'Перевірте варіанти та номер правильної відповіді')
                            material=QuizCreator().create(title,json.dumps(dict(question=f['question'],options=options,answer=answer-1),ensure_ascii=False))
                        elif kind=='text': material=TextCreator().create(title,f['content'])
                        elif kind=='video': material=VideoCreator().create(title,f['content'])
                        else: abort(400)
                        if action=='add_material': db.execute('insert into materials(module,title,content,kind) values(?,?,?,?)',(mid,material.title,material.content,material.kind))
                        else: db.execute('update materials set title=?,content=?,kind=? where id=?',(material.title,material.content,material.kind,material_id))
                else: abort(400)
            if action in ('add_module','delete_module'):
                for student in db.execute('select user from enrollments where course=?',(cid,)).fetchall():
                    bus.publish(db,student['user'],cid)
            return redirect('/edit/'+str(cid))
        modules=[]
        for m in db.execute('select * from modules where course=? order by id',(cid,)):
            materials=[dict(x,quiz=json.loads(x['content']) if x['kind']=='quiz' else None) for x in db.execute('select * from materials where module=? order by id',(m['id'],))]
            modules.append(dict(m,materials=materials))
    return render_template('edit_0.html',c=c,modules=modules)

@bp.route('/reports')
def reports():
    role('admin','teacher')
    with connect() as db:
        rows=db.execute('select u.name,count(distinct c.id) courses,count(e.user) students,coalesce(avg(e.progress),0) rating,coalesce(sum(e.paid),0) revenue from users u join courses c on c.teacher=u.id left join enrollments e on e.course=c.id where ?="admin" or u.id=? group by u.id order by rating desc',(session['role'],session['uid'])).fetchall()
        courses=db.execute("""select c.id,c.title,c.category,u.name teacher,count(e.user) students,coalesce(sum(e.paid),0) revenue,coalesce(avg(e.progress),0) progress from courses c join users u on u.id=c.teacher left join enrollments e on e.course=c.id where ?='admin' or c.teacher=? group by c.id order by students desc,c.id""",(session['role'],session['uid'])).fetchall()
        unique_students=db.execute("select count(distinct e.user) from enrollments e join courses c on c.id=e.course where ?='admin' or c.teacher=?",(session['role'],session['uid'])).fetchone()[0]
    return render_template('reports.html',rows=rows,courses=courses,unique_students=unique_students,total_revenue=sum(c['revenue'] for c in courses),total_enrollments=sum(c['students'] for c in courses),max_students=max((c['students'] for c in courses),default=0) or 1,max_revenue=max((c['revenue'] for c in courses),default=0) or 1,revenue_courses=sorted(courses,key=lambda c:c['revenue'],reverse=True))
