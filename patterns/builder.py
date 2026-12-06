from abc import ABC, abstractmethod
from dataclasses import dataclass

class CourseBuilder:
    def __init__(self): self.data={}; self.modules=[]
    def details(self,**kwargs): self.data.update(kwargs); return self
    def add_module(self,title,materials): self.modules.append((title,materials)); return self
    def build(self,db):
        d=self.data
        cid=db.execute('insert into courses(title,category,level,description,price,teacher) values(?,?,?,?,?,?)',tuple(d[k] for k in ('title','category','level','description','price','teacher'))).lastrowid
        for title,materials in self.modules:
            mid=db.execute('insert into modules(course,title) values(?,?)',(cid,title)).lastrowid
            for m in materials: db.execute('insert into materials(module,title,content,kind) values(?,?,?,?)',(mid,m.title,m.content,m.kind))
        return cid
