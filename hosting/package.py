"""Create a private sibling release for the PHP host, never under a served path."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
import sys,json
root=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1])
dest=Path(sys.argv[2])
assert 'Allow: /' in (source/'robots.txt').read_text()
assert 'data-endpoint="/api/inquiry"' in (source/'contact.html').read_text()
assert (source/'sitemap.xml').is_file() and (source/'restaurant.html').is_file()
files={p.relative_to(source).as_posix():p for p in source.rglob('*') if p.is_file() and not p.name.startswith('.')}
assert not any(n.endswith('.php') or 'photo-' in n for n in files)
files['inquiry.php']=root/'hosting/inquiry.php'
files['.htaccess']=root/'hosting/site.htaccess'
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
    prefix=dest.stem+'/'
    for n,p in files.items():z.write(p,prefix+'public/'+n)
    z.writestr(prefix+'sha256.json',json.dumps({n:sha256(p.read_bytes()).hexdigest() for n,p in files.items()}))
    for name in ['publish-cli.php','revert-cli.php']:z.write(root/'hosting'/name,prefix+name)
with ZipFile(dest) as z:assert z.testzip() is None
print(dest, len(files), dest.stat().st_size)
