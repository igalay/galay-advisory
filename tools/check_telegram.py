"""Read-only deployment check. No sending, polling or webhook changes."""
import http.client
import json
import os
import re
import sys


def inspect(token,owner):
    if not re.fullmatch('[0-9]+:[A-Za-z0-9_-]+',token) or not re.fullmatch('[1-9][0-9]+',owner):
        raise ValueError('No bot configuration')
    def get(method,payload):
        conn=http.client.HTTPSConnection('api.telegram.org',timeout=7)
        try:
            conn.request('POST','/bot'+token+'/'+method,json.dumps(payload).encode(),
                         {'Content-Type':'application/json'})
            response=conn.getresponse()
            data=json.loads(response.read(65536))
            if response.status!=200 or data.get('ok') is not True:
                raise ValueError('Telegram unavailable')
            return data['result']
        finally:
            conn.close()
    bot=get('getMe',{})
    if not bot.get('is_bot') or bot.get('username','').lower()!='galayaibot':
        raise ValueError('Wrong bot')
    chat=get('getChat',{'chat_id':owner})
    if chat.get('type')!='private' or str(chat.get('id'))!=owner:
        raise ValueError('Wrong recipient')
    hook=get('getWebhookInfo',{})
    if not hook.get('url'):return 'no webhook, check polling separately'
    if hook['url']!='https://igalay.com/api/platon':return 'different webhook, preserve existing routing'
    return 'expected webhook, delivery unverified'


if __name__=='__main__':
    try:
        state=inspect(os.getenv('GALAY_BOT_TOKEN',''),os.getenv('GALAY_OWNER_ID',''))
    except (ValueError,OSError,KeyError,AttributeError,http.client.HTTPException):
        sys.exit('Telegram configuration absent or unverified. No changes made.')
    print('@galayaibot and private recipient checked.',state)
