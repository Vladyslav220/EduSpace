from flask import session,abort
def role(*roles):
    if session.get('role') not in roles: abort(403)
def owned(db,cid):
    role('teacher','admin'); c=db.execute('select * from courses where id=?',(cid,)).fetchone()
    if not c or (session['role']!='admin' and c['teacher']!=session['uid']): abort(403)
    return c
