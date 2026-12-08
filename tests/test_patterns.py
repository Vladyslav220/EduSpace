import unittest,sqlite3
from patterns import *
class PatternsTest(unittest.TestCase):
    def test_factory(self):
        self.assertEqual(VideoCreator().create('video','url').kind,'video')
        self.assertEqual(QuizCreator().create('quiz','{}').kind,'quiz')
    def test_observer(self):
        seen=[]
        class Listener:
            def update(self,db,user,course): seen.append((user,course))
        bus=EventBus(); bus.subscribe(Listener()); bus.publish(None,1,2)
        self.assertEqual(seen,[(1,2)])
    def test_builder(self):
        db=sqlite3.connect(':memory:'); db.executescript('create table courses(id integer primary key,title,category,level,description,price,teacher);create table modules(id integer primary key,course,title);create table materials(module,title,content,kind);')
        CourseBuilder().details(title='A',category='B',level='C',description='D',price=1,teacher=2).add_module('M',[TextCreator().create('T','C')]).build(db)
        self.assertEqual(db.execute('select kind from materials').fetchone()[0],'text')
    def test_strategy(self):
        db=sqlite3.connect(':memory:'); db.executescript('create table courses(id,category);create table enrollments(user,course);insert into courses values(1,"A"),(2,"A"),(3,"B");insert into enrollments values(1,1);')
        self.assertEqual(CategoryStrategy().recommend(db,1),[(2,'A')]); self.assertEqual(len(PopularStrategy().recommend(db,1)),2)
if __name__=='__main__': unittest.main()
