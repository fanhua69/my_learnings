import json,sys,pathlib
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from infrastructure.user_repository import UserRepository
from application.user_service import UserService
from presentation.router import Router
port=int(sys.argv[1]) if len(sys.argv)>1 else 8001
router=Router(UserService(UserRepository("app.db")),f"server-{port}")
class H(BaseHTTPRequestHandler):
    def _go(self,method):
        if method=="GET" and self.path in ("/","/index.html"):
            page=pathlib.Path(__file__).parent.parent/"1_client_side/view/index.html"
            out=page.read_bytes()
            self.send_response(200); self.send_header("Content-Type","text/html")
            self.send_header("Content-Length",str(len(out))); self.end_headers(); self.wfile.write(out); return
        body=self.rfile.read(int(self.headers.get("Content-Length",0)))
        code,data=router.dispatch(method,self.path,body)
        out=json.dumps(data).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(out))); self.end_headers(); self.wfile.write(out)
    def do_GET(self): self._go("GET")
    def do_POST(self): self._go("POST")
    def do_PUT(self): self._go("PUT")
    def do_DELETE(self): self._go("DELETE")
    def log_message(self,*a): pass
print(f"backend on {port}"); ThreadingHTTPServer(("127.0.0.1",port),H).serve_forever()
