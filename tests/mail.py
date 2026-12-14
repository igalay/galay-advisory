"""Legacy test filename. Browser → WSGI → isolated Telegram API double."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import threading
from unittest.mock import patch
from wsgiref.simple_server import make_server

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import inquiry

with tempfile.TemporaryDirectory() as tmp, make_server('127.0.0.1',0,inquiry.application) as http:
    db=str(Path(tmp)/'events.db')
    threading.Thread(target=http.serve_forever,daemon=True).start()
    with patch.dict(os.environ,{'GALAY_BOT_TOKEN':'1:test','GALAY_OWNER_ID':'42',
                                   'GALAY_COUNTS':db}),patch('telegram_api.http.client.HTTPSConnection') as api:
        result=api.return_value.getresponse.return_value
        result.status=200
        result.read.return_value=b'{"ok":true,"result":{"chat":{"id":42}}}'
        subprocess.run(['node','tests/journey.cjs',str(http.server_port)],check=True,timeout=75)
        api.return_value.request.assert_called_once()
        msg=json.loads(api.return_value.request.call_args.args[2])
        assert msg['chat_id']=='42' and '@example_user' in msg['text']
        assert 'NEGO — Корпоративное обучение' in msg['text'] and 'Тестовое обращение' in msg['text']
    http.shutdown()
    with sqlite3.connect(db) as conn:
        rows=conn.execute('select section,event,n from counts').fetchall()
        assert ('programs','accepted',1) in rows,rows
        assert ('programs','failed',1) in rows,rows
        assert ('inventory','estimate',1) in rows,rows
    print('Telegram payload, topic and counters OK')
