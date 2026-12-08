from dataclasses import dataclass
@dataclass(frozen=True)
class Enrollment:
    user:int
    course:int
    progress:int
    @property
    def completed(self):
        return self.progress == 100
