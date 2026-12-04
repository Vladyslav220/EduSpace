import sqlite3, os
from pathlib import Path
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
