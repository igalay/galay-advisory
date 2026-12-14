"""WSGI application for POST /api/inquiry, behind a TLS reverse proxy."""
from collections import deque
from email.message import EmailMessage
import json
import counters
import hashlib
import os
import re
import smtplib
import ssl
import threading
import time

salt = os.urandom(16)
recent = deque()
lock = threading.Lock()


def allow(ip):
    ip = hashlib.blake2b(ip.encode(),key=salt,digest_size=16).digest()
    now = time.monotonic()
    with lock:
        while recent and recent[0][0] < now - 600:
            recent.popleft()
        if len(recent) >= 100 or sum(addr == ip for _, addr in recent) >= 5:
            return False
        recent.append((now, ip))
        return True


def deliver(data):
    message = EmailMessage()
    message['From'] = os.environ['SMTP_FROM']
    message['To'] = 'evgeniy@igalay.com'
    message['Reply-To'] = data['email']
    message['Subject'] = 'igalay.com — ' + data['topic']
    message.set_content('{name} <{email}>\n\n{task}'.format(**data))
    with smtplib.SMTP_SSL(os.environ['SMTP_HOST'], 465, timeout=8,
                          context=ssl.create_default_context()) as smtp:
        smtp.login(os.environ['SMTP_USER'], os.environ['SMTP_PASSWORD'])
        smtp.send_message(message)


def application(env, start_response):
    def reply(status):
        start_response(status, [('Content-Type','application/json'), ('Cache-Control','no-store')])
        return [json.dumps({'accepted': status.startswith('2')}).encode()]

    path = env.get('PATH_INFO')
    if path not in ('/api/inquiry','/api/metrics'):
        return reply('404 Not Found')
    if env.get('REQUEST_METHOD') != 'POST':
        return reply('405 Method Not Allowed')
    if env.get('HTTP_ORIGIN') != 'https://igalay.com':
        return reply('403 Forbidden')
    if env.get('CONTENT_TYPE','').split(';')[0] != 'application/json':
        return reply('415 Unsupported Media Type')
    try:
        length = int(env.get('CONTENT_LENGTH',''))
        if not 0 < length <= 16384:
            return reply('413 Payload Too Large')
        payload = json.loads(env['wsgi.input'].read(length))
        if path == '/api/metrics':
            code = counters.record(payload)
            return reply({200:'200 OK',400:'400 Bad Request',503:'503 Service Unavailable'}[code])
        if not isinstance(payload,dict) or payload.get('website') or payload.get('consent') != 'yes':
            raise ValueError
        data = {}
        for key, limit in {'name':80,'email':254,'topic':120,'task':1000}.items():
            value = payload.get(key)
            if not isinstance(value,str) or not value.strip() or len(value)>limit:
                raise ValueError
            if key != 'task' and re.search(r'[\x00-\x1f\x7f]',value):
                raise ValueError
            data[key] = value.strip()
        if not re.fullmatch(r"[a-zA-Z0-9_+.'%-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,63}",data['email']):
            raise ValueError
    except (ValueError, RecursionError):
        return reply('400 Bad Request')
    ip = env.get('REMOTE_ADDR','')
    if ip in ('127.0.0.1','::1'):
        ip = env.get('HTTP_X_FORWARDED_FOR',ip).split(',')[-1].strip()
    if not allow(ip):
        return reply('429 Too Many Requests')
    try:
        deliver(data)
    except (KeyError, OSError, ValueError, smtplib.SMTPException):
        return reply('503 Service Unavailable')
    return reply('200 OK')
