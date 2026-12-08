import sqlite3, os, json
from pathlib import Path
from werkzeug.security import generate_password_hash
from patterns import *
DB=os.environ.get("EDUSPACE_DB",str(Path(__file__).resolve().parents[1]/"education.db"))
def connect():
    db=sqlite3.connect(DB); db.row_factory=sqlite3.Row; db.execute('pragma foreign_keys=on'); return db
def init():
    with connect() as db:
        db.executescript('''create table if not exists users(id integer primary key,name text,email text unique,password text,role text);
create table if not exists courses(id integer primary key,title text,category text,level text,description text,price integer,teacher integer references users(id));
create table if not exists modules(id integer primary key,course integer references courses(id),title text);
create table if not exists materials(id integer primary key,module integer references modules(id),title text,content text,kind text);
create table if not exists enrollments(user integer references users(id),course integer references courses(id),paid integer,progress integer default 0,primary key(user,course));
create table if not exists attempts(user integer references users(id),module integer references modules(id),score integer,primary key(user,module));
create table if not exists quiz_history(id integer primary key, user integer references users(id), module integer references modules(id), score integer not null, answers text not null, submitted_at text default current_timestamp);
create table if not exists certificates(id integer primary key,user integer,course integer,unique(user,course));''')
        if not db.execute('select 1 from users').fetchone():
            for name,role in [('Студент','student'),('Викладач','teacher'),('Адміністратор','admin')]: db.execute('insert into users(name,email,password,role) values(?,?,?,?)',(name,role+'@demo.ua',generate_password_hash('Demo1234'),role))
            for name,email in [('Олена Коваль','marketing@demo.ua'),('Марія Бойко','design@demo.ua')]:
                db.execute('insert into users(name,email,password,role) values(?,?,?,?)',(name,email,generate_password_hash('Demo1234'),'teacher'))
            db.execute("update users set name='Андрій Мельник' where id=2")
            from repositories.seed import seed
            seed(db)

        for i in range(1,4):
            for old,new in [("2-Веброзробка", "2-Web"),("4-Digital-маркетинг", "4-Digital")]:
                db.execute("update materials set content=? where kind='video' and content=?", (f"/static/videos/{new}-{i}.mp4", f"/static/videos/{old}-{i}.mp4"))
        from repositories.seed import upgrade_lessons
        upgrade_lessons(db)
