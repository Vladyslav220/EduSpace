from flask import Blueprint, request, session, redirect, jsonify, render_template, abort
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3,json
from repositories.database import connect
from services.access import role,owned
from services.learning import bus
from patterns import *
bp=Blueprint("auth",__name__)

@bp.route('/login',methods=['GET','POST'])
@bp.route('/register',methods=['GET','POST'])
def auth():
    reg=request.path=='/register'; error=''
    if request.method=='POST':
        with connect() as db:
            if reg:
                try:
                    cursor = db.execute('insert into users(name,email,password,role) values(?,?,?,?)', (request.form['name'], request.form['email'], generate_password_hash(request.form['password']), 'student'))
                    db.commit()
                    session.clear()
                    session.update(uid=cursor.lastrowid, role='student')
                    return redirect('/dashboard')
                except sqlite3.IntegrityError:
                    error = 'Email вже існує'
            else:
                u=db.execute('select * from users where email=?',(request.form['email'],)).fetchone()
                if u and check_password_hash(u['password'],request.form['password']): session.update(uid=u['id'],role=u['role']); return redirect('/dashboard')
                error='Невірні дані'
    return render_template('auth_0.html',reg=reg,error=error)

@bp.route('/logout')
def logout(): session.clear(); return redirect('/')
