"""Build the static site using Python 3 standard library only."""
from pathlib import Path
import shutil
root = Path(__file__).resolve().parent
out = root / 'dist'
out.mkdir(exist_ok=True)
for page in root.glob('*.html'):
    shutil.copy2(page, out / page.name)
shutil.copytree(root / 'assets', out / 'assets', dirs_exist_ok=True)
print(f'Built {len(list(out.glob("*.html")))} HTML pages in {out}')
