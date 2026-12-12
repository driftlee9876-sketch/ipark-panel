import unittest,threading,http.client,base64
from bridge import servers,private
from unittest.mock import patch
class Tests(unittest.TestCase):
    def test_share(self):
        local,lan=servers("127.0.0.1","127.0.0.1","abc",0)
        for s in (local,lan):
            threading.Thread(target=s.serve_forever,daemon=True).start()
            self.addCleanup(s.server_close)
            self.addCleanup(s.shutdown)
        auth={"Authorization":"Basic "+base64.b64encode(b'ha:abc').decode()}
        headers={"Origin":"http://"+local.hostport,"Content-Type":"image/jpeg","X-Session":local.token}
        def request(s,path,headers={},body=None):
            c=http.client.HTTPConnection(*s.server_address,timeout=3)
            self.addCleanup(c.close)
            c.request("POST" if body is not None else "GET",path,body,headers)
            return c.getresponse()
        frame=b'\xff\xd8demo\xff\xd9'
        self.assertIn(local.token.encode(),request(local,"/").read())
        self.assertEqual(request(lan,"/stream.mjpg").status,401)
        self.assertEqual(request(lan,"/snapshot.jpg",auth).status,503)
        self.assertEqual(request(local,"/frame",{},frame).status,403)
        self.assertEqual(request(lan,"/frame",headers,frame).status,403)
        self.assertEqual(request(local,"/frame",headers,frame).status,204)
        self.assertEqual(request(lan,"/snapshot.jpg",auth).read(),frame)
        stream=request(lan,"/stream.mjpg",auth)
        self.assertEqual(stream.readline(),b'--iparkframe\r\n')
        stream.readline();stream.readline();stream.readline()
        self.assertEqual(stream.read(len(frame)),frame)
        lan.allowed="192.168.1.2"
        self.assertEqual(request(lan,"/snapshot.jpg",auth).status,403)
        lan.allowed="127.0.0.1"
        with patch("bridge.time.monotonic",return_value=lan.frames.item[0]+5):
            self.assertFalse(lan.frames.get())
        self.assertEqual(request(local,"/stop",headers,b"").status,204)
        self.assertEqual(request(lan,"/snapshot.jpg",auth).status,503)
        for ip in ("8.8.8.8","127.0.0.1","0.0.0.0"):
            with self.assertRaises(ValueError):private(ip)
if __name__=="__main__": unittest.main()
