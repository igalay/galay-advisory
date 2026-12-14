from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.check_telegram import inspect

with patch('http.client.HTTPSConnection') as client:
    connection=client.return_value
    result=connection.getresponse.return_value
    result.status=200
    result.read.side_effect=[
        b'{"ok":true,"result":{"is_bot":true,"username":"galayaibot"}}',
        b'{"ok":true,"result":{"type":"private","id":42}}',
        b'{"ok":true,"result":{"url":"https://other.invalid/hook"}}',
        b'{"ok":true,"result":{"is_bot":true,"username":"anotherbot"}}']
    assert inspect('1:fake','42').startswith('different webhook')
    try:inspect('1:fake','42')
    except ValueError:pass
    else:raise AssertionError('Wrong bot accepted')
    assert [args.args[1].split('/')[-1] for args in connection.request.call_args_list]==[
        'getMe','getChat','getWebhookInfo','getMe']
print('Read-only Telegram check OK')
