"""Build the static site using Python 3 standard library only."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
out=root/'dist'
if out.exists():shutil.rmtree(out)
out.mkdir()
pages=list(root.glob('*.html'))
for directory in ['programs','ai']:
    if (root/directory).exists():pages.extend((root/directory).rglob('*.html'))
for page in pages:
    target=out/page.relative_to(root);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(page,target)
shutil.copytree(root/'assets',out/'assets',dirs_exist_ok=True)
print(f'Built {len(pages)} HTML pages in {out}')
