from core import *
from http.server import BaseHTTPRequestHandler,HTTPServer
import tempfile
data=os.urandom(2500000)
class Fixture(BaseHTTPRequestHandler):
 def do_GET(self):
  assert self.headers['Range']=='bytes=1000000-'
  self.send_response(206);self.send_header('Content-Range','bytes 1000000-2499999/2500000');self.send_header('Content-Length','1500000');self.end_headers();self.wfile.write(data[1000000:])
with tempfile.TemporaryDirectory(dir='.') as d:
 server=HTTPServer(('127.0.0.1',0),Fixture);threading.Thread(target=server.handle_request,daemon=True).start()
 h=hashlib.sha256(data).hexdigest();folder=Path(d);(folder/(h+'.part')).write_bytes(data[:1000000])
 info=('fixture.dat',f'http://127.0.0.1:{server.server_port}/data',h,len(data))
 p=download(info,folder,print,threading.Event())
 assert p.read_bytes()==data
 print('Resume + SHA256 verified')
