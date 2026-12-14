"""Install the pinned data files outside the website. No remote executable code."""
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import urllib.request

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from semantic import HASHES

SOURCE='https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/'
location=Path(sys.argv[1]).resolve()
if location.is_relative_to(Path(__file__).resolve().parents[1]):
    raise SystemExit('Select a model directory outside the repository')
location.mkdir(parents=True,exist_ok=True)
for name,expected in HASHES.items():
    dest=location/name
    if dest.exists():
        if sha256(dest.read_bytes()).hexdigest()!=expected:
            raise SystemExit('Different file already exists: '+name)
        print('Verified',name)
        continue
    url=SOURCE+('onnx/model_quantized.onnx' if name=='model.onnx' else name)
    with tempfile.TemporaryDirectory(dir=location) as tmp:
        part=Path(tmp)/name
        digest=sha256()
        with urllib.request.urlopen(url,timeout=90) as stream,part.open('wb') as out:
            while block:=stream.read(1048576):
                out.write(block)
                digest.update(block)
        if digest.hexdigest()!=expected:
            raise SystemExit('Checksum mismatch: '+name)
        part.replace(dest)
        print('Installed',name)
