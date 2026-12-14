"""Exercise browser → WSGI → local TLS SMTP sink without external mail."""
import email.policy
from email.parser import BytesParser
import os
from pathlib import Path
import socketserver
import sqlite3
import ssl
import subprocess
import sys
import tempfile
import threading
from unittest.mock import patch
from wsgiref.simple_server import make_server

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import inquiry


class Sink(socketserver.StreamRequestHandler):
    def handle(self):
        def reply(s):
            self.wfile.write((s+'\r\n').encode())
        reply('220 localhost')
        while line := self.rfile.readline():
            cmd = line.split()[0].upper()
            if cmd == b'EHLO':
                reply('250-localhost')
                reply('250 AUTH PLAIN')
            elif cmd == b'AUTH':
                reply('235 OK')
            elif cmd == b'DATA':
                reply('354 input')
                lines = []
                while data := self.rfile.readline():
                    if data == b'.\r\n':
                        break
                    lines.append(data)
                body = b''.join(lines)
                self.server.inbox.append(BytesParser(policy=email.policy.default).parsebytes(body))
                reply('250 OK')
            elif cmd == b'QUIT':
                reply('221 Bye')
                break
            else:
                reply('250 OK')


with tempfile.TemporaryDirectory() as tmp:
    key,cert,db = (str(Path(tmp)/f) for f in ('key.pem','cert.pem','events.db'))
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1',
                    '-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost',
                    '-keyout',key,'-out',cert],check=True,stderr=subprocess.DEVNULL)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert,key)
    with socketserver.TCPServer(('127.0.0.1',0),Sink) as smtp, make_server('127.0.0.1',0,inquiry.application) as http:
        smtp.inbox=[]
        smtp.socket=context.wrap_socket(smtp.socket,server_side=True)
        for server in (smtp,http):
            threading.Thread(target=server.serve_forever,daemon=True).start()
        client=inquiry.smtplib.SMTP_SSL
        def local(host,port,**kwargs):
            assert host=='localhost' and port==465
            kwargs['context'].load_verify_locations(cert)
            return client('localhost',smtp.server_address[1],**kwargs)
        with patch.dict(os.environ,{'SMTP_HOST':'localhost','SMTP_USER':'test','SMTP_PASSWORD':'example',
                                   'SMTP_FROM':'test@example.org','GALAY_COUNTS':db}),patch('inquiry.smtplib.SMTP_SSL',local):
            subprocess.run(['node','tests/journey.cjs',str(http.server_port)],check=True,timeout=75)
        for server in (http,smtp):
            server.shutdown()
        assert len(smtp.inbox)==1
        msg=smtp.inbox[0]
        assert msg['To']=='evgeniy@igalay.com' and msg['Reply-To']=='test@example.org'
        assert 'NEGO — Gold' in msg['Subject'] and 'Тестовое обращение' in msg.get_content()
        with sqlite3.connect(db) as conn:
            rows=conn.execute('select section,event,n from counts').fetchall()
            assert ('programs','accepted',1) in rows,rows
            assert ('programs','failed',1) in rows,rows
            assert ('inventory','estimate',1) in rows,rows
        print('TLS test inbox, Reply-To, topic and counters OK')
