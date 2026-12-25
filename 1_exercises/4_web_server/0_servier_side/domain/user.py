from dataclasses import dataclass
@dataclass
class User:
    id:int|None; name:str; email:str
    def to_dict(self): return {"id":self.id,"name":self.name,"email":self.email}
