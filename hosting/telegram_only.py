"""Prepare the Telegram-only form and matching disclosure for the legacy GALAY AI site."""
from pathlib import Path
from hashlib import sha256
import sys

root,out=map(Path,sys.argv[1:])
for file in ('request.php','privacy.html'):
    before=(root/file).read_bytes()
    src=before.decode()
    if file=='request.php':
        assert sha256(before).hexdigest()=='254a6073032d4211e8671415b3901539a74c7fda3674e941f437bf232e94e155'
        src=src.replace('Основной канал — Telegram (бот @galayaibot), копия — на почту.', 'Заявки только в Telegram (@galayaibot).')
        src=src[:src.index('/* 2. Почта')]+'$ok = $sentTelegram;\n'+src[src.index('if ($ok) { rewind($lock)'):]
        assert 'mail(' not in src and '$sentMail' not in src
    else:
        assert src.count(' и может дублироваться на электронную почту оператора')==1
        src=src.replace(' и может дублироваться на электронную почту оператора','')
    (out/file).write_text(src)
    print(file,sha256(src.encode()).hexdigest())
