"""Visible webcam sharing for one local Home Assistant VM. Python 3.10+."""
import base64
import hmac
import ipaddress
import os
from pathlib import Path
import secrets
import socket
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8765
NETWORKS = tuple(map(ipaddress.ip_network, ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16")))

def private(value):
    ip = ipaddress.IPv4Address(value)
    if not any(ip in n for n in NETWORKS):
        raise ValueError("HA의 사설 IPv4 주소를 입력하세요.")
    return str(ip)

class Frames:
    def __init__(self):
        self.lock = threading.Lock()
        self.item = (0, b"")

    def put(self, image):
        with self.lock:
            self.item = (time.monotonic(), image)

    def get(self):
        with self.lock:
            ts, data = self.item
        return data if time.monotonic()-ts < 4 else b""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(8)

    def reply(self, code, data=b"", mime="text/plain"):
        self.send_response(code)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", mime)
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Content-Type-Options","nosniff")
        if code==401:
            self.send_header("WWW-Authenticate",'Basic realm="HA camera"')
        if code!=200 or data:
            self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        if data:
            self.wfile.write(data)

    def local(self):
        return self.server.control and self.headers.get("Host")==self.server.hostport

    def do_POST(self):
        s=self.server
        if not self.local() or self.headers.get("Origin")!="http://"+s.hostport or self.headers.get("X-Session")!=s.token:
            return self.reply(403)
        if self.path=="/stop":
            s.frames.put(b"")
            return self.reply(204)
        if self.path!="/frame" or self.headers.get("Content-Type")!="image/jpeg":
            return self.reply(400)
        try:
            n=int(self.headers.get("Content-Length","0"))
        except ValueError:
            return self.reply(400)
        if not 4<=n<=1500000:
            return self.reply(413)
        data=self.rfile.read(n)
        if len(data)!=n or data[:2]!=b"\xff\xd8" or data[-2:]!=b"\xff\xd9":
            return self.reply(400)
        s.frames.put(data)
        self.reply(204)

    def do_GET(self):
        s=self.server
        if s.control:
            if not self.local() or self.path!="/":
                return self.reply(403)
            return self.reply(200,s.page,"text/html; charset=utf-8")
        if self.client_address[0]!=s.allowed:
            return self.reply(403)
        if not hmac.compare_digest(self.headers.get("Authorization","").encode(),s.auth):
            return self.reply(401)
        if self.path not in ("/stream.mjpg","/snapshot.jpg"):
            return self.reply(404)
        frame=s.frames.get()
        if not frame:
            return self.reply(503)
        if self.path=="/snapshot.jpg":
            return self.reply(200,frame,"image/jpeg")
        self.reply(200,mime="multipart/x-mixed-replace; boundary=iparkframe")
        while frame:
            self.wfile.write(b"--iparkframe\r\nContent-Type: image/jpeg\r\nContent-Length: "+str(len(frame)).encode()+b"\r\n\r\n"+frame+b"\r\n")
            self.wfile.flush()
            time.sleep(.16)
            frame=s.frames.get()

class Server(ThreadingHTTPServer):
    allow_reuse_address=False
    def handle_error(self, request, client_address):
        pass

def servers(host, ha, password, port=PORT):
    lan=Server((host,port),Handler)
    local=Server(("127.0.0.1",0),Handler)
    lan.control=False
    lan.allowed=ha
    lan.auth=b"Basic "+base64.b64encode(("ha:"+password).encode())
    local.control=True
    local.hostport="127.0.0.1:"+str(local.server_port)
    local.token=secrets.token_hex(24)
    local.frames=lan.frames=Frames()
    local.page=(Path(__file__).with_name("camera.html").read_text(encoding="utf-8")
                .replace("@SESSION@",local.token).replace("@HOST@",f"{host}:{lan.server_port}")
                .replace("@HA@",ha).replace("@PASSWORD@",password).encode())
    return local,lan

def main():
    ha=private(input("Home Assistant VM IPv4 (예: 192.168.0.20) > ").strip())
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as route:
        route.connect((ha,8123))
        host=private(route.getsockname()[0])
    if host==ha:
        raise ValueError("윈도우와 HA 가상머신의 IP가 달라야 합니다.")
    folder=Path(os.environ.get("LOCALAPPDATA",Path.home()))/"IParkCamera"
    folder.mkdir(exist_ok=True)
    key=folder/"camera.key"
    if not key.exists():
        with key.open("x",encoding="ascii") as f:
            f.write(secrets.token_hex(20))
    password=key.read_text(encoding="ascii").strip()
    if len(password)!=40 or any(c not in '0123456789abcdef' for c in password):
        raise ValueError("camera.key 형식 오류")
    local,lan=servers(host,ha,password)
    with local,lan:
        for server in (local,lan):
            threading.Thread(target=server.serve_forever,daemon=True).start()
        url="http://"+local.hostport+"/"
        print("브라우저에서 카메라를 시작하세요.",url)
        print("공유 대상",ha,"· 이 창을 닫거나 Ctrl+C를 누르면 종료합니다.")
        webbrowser.open(url)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
        finally:
            local.frames.put(b"")
            local.shutdown()
            lan.shutdown()

if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError) as error:
        print("시작 실패",error)
        raise SystemExit(1)
