"""Loopback preview of the adviser. No Telegram requests or chat logs."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from urllib.parse import urlsplit,unquote
import platon

HOST='127.0.0.1'
PORT=8769
ORIGIN=f'http://{HOST}:{PORT}'


class Preview(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def serve(self,body,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path=='/':
            return self.serve((platon.ROOT.parent/'tools/chat.html').read_bytes(),'text/html;charset=utf-8')
        path=unquote(urlsplit(self.path).path)
        if path.startswith('/site/'):
            path=path[5:]
        elif path not in ('/assets/site.css','/assets/manrope-cyrillic.woff2','/assets/manrope-latin.woff2'):
            return self.send_error(404)
        if path.endswith('/'):path+='index.html'
        file=(platon.ROOT/path.lstrip('/')).resolve()
        if file.is_relative_to(platon.ROOT) and file.is_file() and file.suffix in {
                '.html','.css','.js','.png','.jpg','.webp','.svg','.woff2','.pdf','.ico'}:
            mime=mimetypes.guess_type(str(file))[0] or 'application/octet-stream'
            return self.serve(file.read_bytes(),mime)
        self.send_error(404)

    def do_POST(self):
        if self.path!='/answer' or self.headers.get('Origin')!=ORIGIN:
            return self.send_error(403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=16384:raise ValueError
            data=json.loads(self.rfile.read(n))
            q,context=data['q'],data['context']
            if not isinstance(q,str) or (context!='' and context not in platon.library()):raise ValueError
            draft=data.get('draft')
            if draft is not None:
                if not isinstance(draft,dict) or draft.get('step') not in ('task','contact','confirm'):raise ValueError
                if not all(isinstance(v,str) for v in draft.values()):raise ValueError
            text,page,draft,buttons=platon.dialogue(q,context,draft)
        except (TypeError,KeyError,ValueError):
            return self.send_error(400)
        self.serve(json.dumps(dict(text=text,context=page,draft=draft,buttons=buttons)).encode(),'application/json')


if __name__=='__main__':
    print('E5' if platon.model() else 'Keyword search',ORIGIN,flush=True)
    ThreadingHTTPServer((HOST,PORT),Preview).serve_forever()
