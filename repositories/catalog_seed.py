from repositories.database import connect
from werkzeug.security import generate_password_hash

TEACHERS = {2: ('Андрій Мельник', 'teacher@demo.ua'), 4: ('Олена Коваль', 'marketing@demo.ua'), 5: ('Марія Бойко', 'design@demo.ua')}
COURSES = [('Python з нуля', 'Програмування', 'Початковий', 'Практичний курс: змінні та типи, умови та цикли, функції та колекції.', 0, 2), ('Веброзробка HTML і CSS', 'Програмування', 'Початковий', 'Практичний курс: семантичний html, css та адаптивність, доступність.', 1190, 2), ('SQL та бази даних', 'Програмування', 'Середній', 'Практичний курс: таблиці та ключі, запити select, агрегація.', 1390, 2), ('Digital-маркетинг', 'Маркетинг', 'Початковий', 'Практичний курс: цільова аудиторія, воронка продажів, аналітика кампаній.', 990, 4), ('SMM та контент', 'Маркетинг', 'Середній', 'Практичний курс: контент-стратегія, контент-план, метрики.', 1290, 4), ('UI/UX дизайн', 'Дизайн', 'Початковий', 'Практичний курс: дослідження користувачів, візуальна ієрархія, прототипування.', 1490, 5)]

def seed_catalog():
    with connect() as db:
        ids = {}
        for key, (name, email) in TEACHERS.items():
            user = db.execute('select id, role from users where email=?', (email,)).fetchone()
            if user is None:
                ids[key] = db.execute('insert into users(name,email,password,role) values(?,?,?,?)', (name,email,generate_password_hash('Demo1234'),'teacher')).lastrowid
            elif user['role'] == 'teacher':
                ids[key] = user['id']
        for title, category, level, description, price, teacher in COURSES:
            if teacher in ids and not db.execute('select 1 from courses where title=?', (title,)).fetchone():
                db.execute('insert into courses(title,category,level,description,price,teacher) values(?,?,?,?,?,?)', (title,category,level,description,price,ids[teacher]))
