from domain.user import User
class UserService:  # Application: business rules, no HTTP/SQL
    def __init__(self,repo): self.repo=repo
    def list_users(self): return self.repo.list()
    def get_user(self,i): return self.repo.get(i)
    def create_user(self,name,email):
        if not name or "@" not in email: raise ValueError("name required, email must contain @")
        return self.repo.create(User(None,name,email))
    def update_user(self,i,name,email):
        if not name or "@" not in email: raise ValueError("name required, email must contain @")
        return self.repo.update(User(i,name,email))
    def delete_user(self,i): return self.repo.delete(i)
