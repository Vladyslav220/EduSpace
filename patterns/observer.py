from abc import ABC, abstractmethod
from dataclasses import dataclass

class EventBus:
    def __init__(self): self.listeners=[]
    def subscribe(self,listener): self.listeners.append(listener)
    def publish(self,db,user,course):
        for listener in self.listeners: listener.update(db,user,course)

class ProgressObserver:
    def update(self,db,user,course):
        total=db.execute('select count(*) from modules where course=?',(course,)).fetchone()[0]
        done=db.execute('select count(*) from attempts a join modules m on m.id=a.module where a.user=? and m.course=? and a.score>=70',(user,course)).fetchone()[0]
        db.execute('update enrollments set progress=? where user=? and course=?',(int(100*done/max(total,1)),user,course))

class CertificateObserver:
    def update(self,db,user,course):
        if db.execute('select progress from enrollments where user=? and course=?',(user,course)).fetchone()[0]==100:
            db.execute('insert or ignore into certificates(user,course) values(?,?)',(user,course))
