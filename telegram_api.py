"""Server only. Never include the Telegram URL in error reports."""
import http.client
import json
import os
import re


def send(chat, text, keyboard=None):
    token = os.environ['GALAY_BOT_TOKEN']
    if not re.fullmatch(r'[0-9]+:[A-Za-z0-9_-]+', token) or not str(chat).isdigit():
        raise ValueError('Telegram configuration')
    payload = dict(chat_id=str(chat), text=text, link_preview_options={'is_disabled':True})
    if keyboard:
        payload['reply_markup'] = keyboard
    conn = http.client.HTTPSConnection('api.telegram.org', timeout=8)
    try:
        conn.request('POST','/bot'+token+'/sendMessage',json.dumps(payload).encode(),
                     {'Content-Type':'application/json'})
        result = conn.getresponse()
        data = json.loads(result.read(65536))
        if (result.status != 200 or not isinstance(data,dict) or data.get('ok') is not True
                or str(data.get('result',{}).get('chat',{}).get('id')) != str(chat)):
            raise OSError('Delivery not confirmed')
    except (http.client.HTTPException, AttributeError) as error:
        raise OSError('Telegram unavailable') from None
    finally:
        conn.close()
