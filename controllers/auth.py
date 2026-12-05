import sqlite3
from flask import Blueprint, request, render_template, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from repositories.database import connect

bp = Blueprint('auth', __name__)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    error = ''
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        if not name or '@' not in email or len(password) < 6:
            error = 'Заповніть усі поля. Пароль — від 6 символів.'
        else:
            try:
                with connect() as db:
                    cursor = db.execute('insert into users(name,email,password,role) values(?,?,?,?)',
                               (name, email, generate_password_hash(password), 'student'))
                session.clear()
                session.update(uid=cursor.lastrowid, role='student')
                return redirect('/dashboard')
            except sqlite3.IntegrityError:
                error = 'Email вже існує'
    return render_template('register.html', error=error)

@bp.route('/registered')
def registered():
    return '<h1>Реєстрацію завершено</h1><a href="/">На головну</a>'

@bp.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        with connect() as db:
            user = db.execute('select * from users where email=?', (email,)).fetchone()
        if user and check_password_hash(user['password'], password):
            session.clear()
            session.update(uid=user['id'], role=user['role'])
            return redirect('/dashboard')
        error = 'Невірна пошта або пароль'
    return render_template('login.html', error=error)

@bp.route('/logout')
def logout():
    session.clear()
    return redirect('/')
