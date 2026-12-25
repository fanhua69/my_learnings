import sqlite3
from domain.user import User
class UserRepository:  # Infrastructure: only SQL here
    def __init__(self,db): self.db=db; self._init()
    def _conn(self):
        c=sqlite3.connect(self.db); c.row_factory=sqlite3.Row; return c
    def _init(self):
        with self._conn() as c: c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL)")
    def list(self):
        with self._conn() as c: return [User(r["id"],r["name"],r["email"]) for r in c.execute("SELECT * FROM users ORDER BY id")]
    def get(self,i):
        with self._conn() as c:
            r=c.execute("SELECT * FROM users WHERE id=?",(i,)).fetchone()
            return User(r["id"],r["name"],r["email"]) if r else None
    def create(self,u):
        with self._conn() as c:
            cur=c.execute("INSERT INTO users(name,email) VALUES(?,?)",(u.name,u.email)); u.id=cur.lastrowid; return u
    def update(self,u):
        with self._conn() as c:
            n=c.execute("UPDATE users SET name=?,email=? WHERE id=?",(u.name,u.email,u.id)).rowcount
            return u if n else None
    def delete(self,i):
        with self._conn() as c: return c.execute("DELETE FROM users WHERE id=?",(i,)).rowcount>0
