from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class Material:
    title: str
    content: str
    kind: str

class Creator(ABC):
    @abstractmethod
    def create(self,title,content): ...

class VideoCreator(Creator):
    def create(self,title,content): return Material(title,content,'video')

class TextCreator(Creator):
    def create(self,title,content): return Material(title,content,'text')

class QuizCreator(Creator):
    def create(self,title,content): return Material(title,content,'quiz')
