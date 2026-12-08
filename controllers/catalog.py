from flask import Blueprint, request, session, redirect, jsonify, render_template, abort
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3,json
from repositories.database import connect
from services.access import role,owned
from services.learning import bus
from patterns import *
bp=Blueprint("catalog",__name__)

@bp.route('/')
def index():
    with connect() as db:
        q='%'+request.args.get('q','')+'%'; cat=request.args.get('category',''); level=request.args.get('level','')
        price=request.args.get('price','')
        rows=db.execute('select c.*,u.name instructor from courses c join users u on u.id=c.teacher where (c.title like ? or u.name like ?) and (?="" or category=?) and (?="" or level=?) and (?="" or (?="free" and c.price=0) or (?="paid" and c.price>0))',(q,q,cat,cat,level,level,price,price,price)).fetchall()
    return render_template('index_0.html',rows=rows)

@bp.route('/course/<int:cid>')
def course(cid):
    with connect() as db:
        c=db.execute('select * from courses where id=?',(cid,)).fetchone()
        if not c: abort(404)
        mods=db.execute('select m.*,a.score from modules m left join attempts a on a.module=m.id and a.user=? where m.course=? order by m.id',(session.get('uid'),cid)).fetchall(); enrolled=db.execute('select 1 from enrollments where user=? and course=?',(session.get('uid'),cid)).fetchone()
    return render_template('course_0.html',c=c,mods=mods,enrolled=enrolled)
