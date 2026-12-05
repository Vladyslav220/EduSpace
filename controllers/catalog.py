from flask import Blueprint, render_template, abort, request, session
from repositories.database import connect

bp = Blueprint('catalog', __name__)

@bp.route('/courses')
def catalog():
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '')
    level = request.args.get('level', '')
    price = request.args.get('price', '')
    sql = 'select c.*, u.name as teacher_name from courses c left join users u on u.id=c.teacher where 1=1'
    params = []
    if q:
        sql += ' and (casefold(c.title) like ? or casefold(u.name) like ?)'
        params.extend(['%' + q.casefold() + '%'] * 2)
    if category:
        sql += ' and c.category=?'
        params.append(category)
    if level:
        sql += ' and c.level=?'
        params.append(level)
    if price == 'free':
        sql += ' and c.price=0'
    elif price == 'paid':
        sql += ' and c.price>0'
    with connect() as db:
        db.create_function('casefold', 1, lambda value: (value or '').casefold())
        courses = db.execute(sql + ' order by c.id', params).fetchall()
    return render_template('catalog.html', courses=courses, q=q, category=category, level=level, price=price)

@bp.route('/course/<int:cid>')
def course(cid):
    with connect() as db:
        item = db.execute('select c.*, u.name as teacher_name from courses c left join users u on u.id=c.teacher where c.id=?', (cid,)).fetchone()
        enrolled = db.execute('select 1 from enrollments where user=? and course=?', (session.get('uid'), cid)).fetchone()
        modules = db.execute("select * from modules where course=? order by id", (cid,)).fetchall()
    if item is None:
        abort(404)
    return render_template('course.html', course=item, enrolled=bool(enrolled), modules=modules)
