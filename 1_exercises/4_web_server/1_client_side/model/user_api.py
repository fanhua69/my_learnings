import json,urllib.request
class UserApi:  # Model: talks REST to load balancer
    def __init__(self,base="http://127.0.0.1:8000"): self.base=base
    def _req(self,method,path,data=None):
        req=urllib.request.Request(self.base+path,method=method,
            data=json.dumps(data).encode() if data else None,
            headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req) as r: return json.loads(r.read())
    def list_users(self): return self._req("GET","/users")
    def create_user(self,name,email): return self._req("POST","/users",{"name":name,"email":email})
    def delete_user(self,i): return self._req("DELETE",f"/users/{i}")
