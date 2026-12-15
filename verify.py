"""Offline release checks. Run after build.py. Does not send messages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import io
import json
import xml.etree.ElementTree as ET
from unittest.mock import patch
import inquiry

root = Path(__file__).resolve().parent / 'dist'
live = (root/'sitemap.xml').exists()
targets = {}
refs = []
titles = set()
descriptions = set()
canonical = set()


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.h1 = 0
        self.art = 0
        self.meta = {}
        self.title = ''
        self.schema = ''
        self.current = None
        self.canonical = None

    def handle_starttag(self, tag, items):
        attrs = dict(items)
        if tag == 'img' and 'spot-art' in attrs.get('class', '').split():
            assert attrs.get('alt') == '' and attrs.get('width') and attrs.get('height'), self.path
            assert 'assets/art/' in attrs['src'], self.path
            if self.path.parent.name == 'ai':
                assert '/sup-' in attrs['src'], self.path
            self.art += 1
        if tag == 'title' or attrs.get('type') == 'application/ld+json':
            self.current = tag
        if tag == 'meta':
            self.meta[attrs.get('name',attrs.get('property'))] = attrs.get('content')
        if tag == 'h1':
            self.h1 += 1
        if attrs.get('rel') == 'canonical':
            self.canonical = attrs['href']
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, (self.path,attrs['id'])
            self.ids.add(attrs['id'])
        for attr in ('href','src'):
            if attr in attrs:
                url = urlsplit(attrs[attr])
                if not url.scheme and not url.netloc:
                    dest = (root/url.path.lstrip('/') if url.path.startswith('/') else
                            self.path.parent/unquote(url.path) if url.path else self.path)
                    if dest.is_dir():
                        dest = dest/'index.html'
                    refs.append((self.path,dest.resolve(),unquote(url.fragment)))

    def handle_data(self, data):
        if self.current == 'title':
            self.title += data
        if self.current == 'script':
            self.schema += data

    def handle_endtag(self,tag):
        if tag == self.current:
            self.current = None


for file in root.rglob('*.html'):
    doc = Page(file)
    source = file.read_text()
    doc.feed(source)
    targets[file] = doc.ids
    assert doc.art, file
    assert doc.h1 == 1 and doc.title and doc.title not in titles, file
    titles.add(doc.title)
    if file.name == '404.html':
        assert 'noindex' in doc.meta['robots']
        continue
    assert doc.meta['description'] and doc.meta['description'] not in descriptions, file
    descriptions.add(doc.meta['description'])
    assert doc.canonical and doc.canonical not in canonical, file
    canonical.add(doc.canonical)
    assert doc.meta['og:url'] == doc.canonical
    graph = json.loads(doc.schema)['@graph']
    assert graph
    if file.parent.parent.name == 'programs':
        assert 'в Telegram вы получите' not in source
        assert 'course-price' in doc.ids and 'course-faq' in doc.ids
        assert any(g['@type']=='Course' for g in graph)
    if not live:
        assert 'name="metrics"' not in source
    if file.parent.parent != root or file.parent.name != 'ai':
        if file!=root/'index.html':
            assert any(g['@type']=='BreadcrumbList' for g in graph)
    if file == root/'index.html':
        assert 'assets/advisory-v21.css' in source
        routes = (root/'assets/advisory-v21.js').read_text()
        import re
        for name in ('pageTitles','services','stories'):
            block = routes.split('const '+name+' = {',1)[1].split('\n};',1)[0]
            doc.ids.update(re.findall(r"^  '?([a-z0-9-]+)'?:", block, re.M))
    else:
        assert 'assets/practice.css' in source
    assert 'data-open-group' not in source and '#calendar' not in source
    assert 'download="GALAY-Advisory.pdf"' in source,file
    assert ('noindex' in doc.meta['robots']) != live
    assert 'тестовой форме' not in source and 'Тестовая форма' not in source
assert len(targets) == 50
# Previously bundled photos and presentations must stay outside both builds.
for file in root.rglob('*'):
    assert not file.name.startswith(('photo-1.jpg','photo-2.jpg','programma_','programma-')), file
for file in root.glob('programs/*/index.html'):
    assert '/uploads/2024/02/programma' not in file.read_text(), file
guides = list((root/'assets/guides').glob('*.pdf'))
assert len(guides) == 4
for file in guides:
    data=file.read_bytes()
    assert data.startswith(b'%PDF-') and b'/Subtype /Image' not in data, file
for src,dest,fragment in refs:
    assert dest.is_file() and root in dest.parents, (src,dest)
    assert not fragment or fragment in targets[dest], (src,dest,fragment)
# The legacy /ai/ mirror has a separate entry point now that the main site links to Lab.
reachable = {root/'index.html',root/'ai/index.html',root/'ai/privacy.html',root/'ai/blog.html'}
while True:
    more = {dest for src,dest,_ in refs if src in reachable and dest in targets} - reachable
    if not more:
        break
    reachable.update(more)
assert set(targets)-reachable == {root/'404.html'}, set(targets)-reachable
if live:
    urls = {e.text for e in ET.parse(root/'sitemap.xml').findall('.//{*}loc')}
    assert urls == {u for u in canonical if u.startswith('https://igalay.com/')}
    assert 'Sitemap:' in (root/'robots.txt').read_text()
else:
    assert 'Disallow: /' in (root/'robots.txt').read_text()
print(len(targets),'pages,',len(refs),'local references OK')

sample = dict(name='Тест',reply='test@example.org',topic='NEGO',task='Проба',consent='yes')
def request(origin='https://igalay.com', **changes):
    body = json.dumps(dict(sample,**changes)).encode()
    env = {'PATH_INFO':'/api/inquiry','REQUEST_METHOD':'POST','HTTP_ORIGIN':origin,
           'CONTENT_TYPE':'application/json','CONTENT_LENGTH':str(len(body)),'wsgi.input':io.BytesIO(body)}
    statuses = []
    response = inquiry.application(env,lambda s,h:statuses.append(int(s[:3])))
    assert json.loads(response[0])['accepted'] == (statuses[0] == 200)
    return statuses[0]

with patch('telegram_api.http.client.HTTPSConnection') as api, patch.dict('os.environ',{
    'GALAY_BOT_TOKEN':'1:test','GALAY_OWNER_ID':'42'}):
    for address in ('@test_user','+375 29 123-45-67','test@example.org'):
        assert inquiry.platon.valid_contact(address)
    for address in ('bad','@','123','a@@a.ru'):
        assert not inquiry.platon.valid_contact(address)
    assert request(consent='') == request(task=' ') == request(website='bot') == 400
    assert request(topic='test\nBcc: test@example.org') == request(reply='bad') == 400
    assert request(origin='https://example.org') == 403
    api.assert_not_called()
    response=api.return_value.getresponse.return_value
    response.status=200
    response.read.return_value=b'{"ok":true,"result":{"chat":{"id":42}}}'
    assert request() == 200
    body=json.loads(api.return_value.request.call_args.args[2])
    assert body['chat_id']=='42' and sample['reply'] in body['text']
    response.read.return_value=b'{"ok":false}'
    assert request() == 503
    api.side_effect = OSError()
    assert [request() for _ in range(4)] == [503,503,503,429]
print('Inquiry validations, mock Telegram, failure and throttling OK')
