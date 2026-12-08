from flask import Blueprint, request, session, redirect, jsonify, render_template, abort
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3,json
from repositories.database import connect
from services.access import role,owned
from services.learning import bus
from patterns import *
bp=Blueprint("api",__name__)

@bp.get('/api/courses')
def api_courses():
    with connect() as db: return jsonify([dict(r) for r in db.execute('select * from courses')])

@bp.get('/api/courses/<int:cid>')
def api_course(cid):
    with connect() as db: r=db.execute('select * from courses where id=?',(cid,)).fetchone()
    return jsonify(dict(r)) if r else (jsonify(error='Not found'),404)

@bp.post('/api/enrollments')
def api_enroll():
    role('student')
    data=request.get_json(silent=True) or {}
    cid=data.get('course_id')
    with connect() as db:
        if not db.execute('select 1 from courses where id=?',(cid,)).fetchone(): return jsonify(error='Course not found'),404
        cur=db.execute('insert or ignore into enrollments(user,course,paid) select ?,id,price from courses where id=?',(session['uid'],cid))
        return jsonify(course_id=cid),201 if cur.rowcount else 200

@bp.get('/api/enrollments')
def api_enrollments():
    role('student')
    with connect() as db: return jsonify([dict(r) for r in db.execute('select * from enrollments where user=?',(session['uid'],))])
