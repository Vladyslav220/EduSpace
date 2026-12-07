import os
import secrets
from flask import Flask, session, redirect, render_template
from werkzeug.security import generate_password_hash
from repositories.database import init, connect
from controllers.auth import bp
from controllers.catalog import bp as catalog_bp
from repositories.catalog_seed import seed_catalog
from repositories.module_seed import seed_modules
from controllers.learning import bp as learning_bp
from services.progress import update_progress
from controllers.management import bp as management_bp
from controllers.api import bp as api_bp
from patterns.strategy import CategoryStrategy, PopularStrategy

app = Flask(__name__)
app.secret_key = os.environ.get('EDUSPACE_SECRET') or secrets.token_hex(32)
init()
with connect() as db:
    db.execute("insert or ignore into users(name,email,password,role) values(?,?,?,?)", ('Адміністратор','admin@demo.ua',generate_password_hash('Demo1234'),'admin'))
app.register_blueprint(bp)
app.register_blueprint(catalog_bp)
app.register_blueprint(learning_bp)
app.register_blueprint(management_bp)
app.register_blueprint(api_bp)
# Seed the initial catalogue once, preserving subsequent teacher edits.
with connect() as db:
    db.execute('create table if not exists app_settings(key text primary key)')
    seeded = db.execute("select 1 from app_settings where key='catalog_seeded'").fetchone()
if not seeded:
    with connect() as db:
        has_courses = db.execute("select 1 from courses limit 1").fetchone()
        has_modules = db.execute("select 1 from modules limit 1").fetchone()
    if not has_courses:
        seed_catalog()
    if not has_modules:
        seed_modules()
    with connect() as db:
        db.execute("insert or ignore into app_settings values('catalog_seeded')")

@app.before_request
def validate_session():
    if 'uid' in session:
        with connect() as db:
            user = db.execute('select role from users where id=?', (session['uid'],)).fetchone()
        if user is None:
            session.clear()
        else:
            session['role'] = user['role']

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/dashboard')
def dashboard():
    if not session.get('uid'):
        return redirect('/login')
    with connect() as db:
        user = db.execute('select name,role from users where id=?', (session['uid'],)).fetchone()
    if user is None:
        session.clear()
        return redirect('/login')
    if user['role'] == 'admin':
        return redirect('/admin')
    if user['role'] == 'teacher':
        return redirect('/teacher')
    with connect() as db:
        for row in db.execute('select course from enrollments where user=?', (session['uid'],)).fetchall():
            update_progress(db, session['uid'], row['course'])
        courses = db.execute('select c.*, e.progress from enrollments e join courses c on c.id=e.course where e.user=? order by c.id', (session['uid'],)).fetchall()
        certificates = db.execute('select s.id,c.title from certificates s join courses c on c.id=s.course where s.user=? order by s.id', (session['uid'],)).fetchall()
        recommendations = (CategoryStrategy().recommend(db, session['uid']) or PopularStrategy().recommend(db, session['uid'])) if user['role'] == 'student' else []
    return render_template('student.html', user=user, courses=courses, certificates=certificates, recommendations=recommendations, roles={'student':'Студент','teacher':'Викладач','admin':'Адміністратор'})

if __name__ == '__main__':
    app.run()
