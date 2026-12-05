from flask import Blueprint, render_template, abort
from repositories.database import connect

bp = Blueprint('catalog', __name__)

@bp.route('/courses')
def catalog():
    with connect() as db:
        courses = db.execute('select c.*, u.name as teacher_name from courses c left join users u on u.id=c.teacher order by c.id').fetchall()
    return render_template('catalog.html', courses=courses)

@bp.route('/course/<int:cid>')
def course(cid):
    with connect() as db:
        item = db.execute('select c.*, u.name as teacher_name from courses c left join users u on u.id=c.teacher where c.id=?', (cid,)).fetchone()
    if item is None:
        abort(404)
    return render_template('course.html', course=item)
