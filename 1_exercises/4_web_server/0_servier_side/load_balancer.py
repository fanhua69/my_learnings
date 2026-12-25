import http.client,itertools
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
BACKENDS=[8001,8002]; cycle=itertools.cycle(BACKENDS)  # round-robin
class H(BaseHTTPRequestHandler):
    def _go(self,method):
        body=self.rfile.read(int(self.headers.get("Content-Length",0)))
        port=next(cycle)
        conn=http.client.HTTPConnection("127.0.0.1",port,timeout=5)
        conn.request(method,self.path,body,{"Content-Type":"application/json"})
        r=conn.getresponse(); out=r.read()
        self.send_response(r.status); self.send_header("Content-Type",r.getheader("Content-Type","application/json"))
        self.send_header("X-Backend",str(port)); self.send_header("Content-Length",str(len(out)))
        self.end_headers(); self.wfile.write(out)
    def do_GET(self): self._go("GET")
    def do_POST(self): self._go("POST")
    def do_PUT(self): self._go("PUT")
    def do_DELETE(self): self._go("DELETE")
    def log_message(self,*a): pass
print("load balancer on 8000 -> 8001,8002"); ThreadingHTTPServer(("127.0.0.1",8000),H).serve_forever()
