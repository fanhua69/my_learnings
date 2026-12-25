import json
class UserController:  # Presentation: HTTP <-> DTO, calls service
    def __init__(self,service,instance): self.s=service; self.instance=instance
    def handle(self,method,path,body):
        parts=[p for p in path.split("/") if p]
        if parts==["users"] and method=="GET":
            return 200,{"instance":self.instance,"users":[u.to_dict() for u in self.s.list_users()]}
        if parts==["users"] and method=="POST":
            d=json.loads(body or b"{}")
            try: u=self.s.create_user(d.get("name",""),d.get("email",""))
            except ValueError as e: return 400,{"error":str(e)}
            return 201,u.to_dict()
        if len(parts)==2 and parts[0]=="users" and parts[1].isdigit():
            i=int(parts[1])
            if method=="GET":
                u=self.s.get_user(i); return (200,u.to_dict()) if u else (404,{"error":"not found"})
            if method=="PUT":
                d=json.loads(body or b"{}")
                try: u=self.s.update_user(i,d.get("name",""),d.get("email",""))
                except ValueError as e: return 400,{"error":str(e)}
                return (200,u.to_dict()) if u else (404,{"error":"not found"})
            if method=="DELETE":
                return (200,{"deleted":i}) if self.s.delete_user(i) else (404,{"error":"not found"})
        return 404,{"error":"no route"}
