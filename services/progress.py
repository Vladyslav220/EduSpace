PASS_SCORE = 70


def update_progress(db, user, course):
    total, passed = db.execute('''select count(m.id), count(case when a.score >= ? then 1 end)
        from modules m left join attempts a on a.module=m.id and a.user=?
        where m.course=?''', (PASS_SCORE, user, course)).fetchone()
    progress = round(100 * passed / total) if total else 0
    db.execute('update enrollments set progress=? where user=? and course=?', (progress, user, course))
    if total and passed == total:
        db.execute("insert or ignore into certificates(user,course) select user,course from enrollments where user=? and course=?", (user, course))
    return progress
