class UserViewModel:  # MVVM: state + commands, no UI code
    def __init__(self,api): self.api=api; self.users=[]; self.instance=""
    def refresh(self):
        d=self.api.list_users(); self.users=d["users"]; self.instance=d["instance"]
    def add(self,name,email): self.api.create_user(name,email); self.refresh()
    def remove(self,i): self.api.delete_user(i); self.refresh()
