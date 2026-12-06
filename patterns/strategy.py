from abc import ABC, abstractmethod
from dataclasses import dataclass

class RecommendationStrategy(ABC):
    @abstractmethod
    def recommend(self,db,user): ...

class PopularStrategy(RecommendationStrategy):
    def recommend(self,db,user): return db.execute('select c.* from courses c left join enrollments e on e.course=c.id where c.id not in(select course from enrollments where user=?) group by c.id order by count(e.user) desc',(user,)).fetchall()

class CategoryStrategy(RecommendationStrategy):
    def recommend(self,db,user): return db.execute('select * from courses where category in(select c.category from courses c join enrollments e on c.id=e.course where e.user=?) and id not in(select course from enrollments where user=?)',(user,user)).fetchall()
