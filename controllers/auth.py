import sqlite3
from flask import Blueprint, request, render_template, redirect
from werkzeug.security import generate_password_hash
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
                    db.execute('insert into users(name,email,password,role) values(?,?,?,?)',
                               (name, email, generate_password_hash(password), 'student'))
                return redirect('/registered')
            except sqlite3.IntegrityError:
                error = 'Email вже існує'
    return render_template('register.html', error=error)

@bp.route('/registered')
def registered():
    return '<h1>Реєстрацію завершено</h1><a href="/">На головну</a>'
