"""Requires the pinned local E5 files. No network or Telegram calls."""
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import platon

index=platon.model()
assert index is not None, 'Set GALAY_E5_DIR before running this test'
assert set(platon.library()).issubset(index.keys)
assert all('faq:'+q in index.keys for q in platon.questions())
cases=[
    ('Клиенты жалуются что им грубят','programs/iskrennij-servis/index.html'),
    ('Покупатели недовольны общением с работниками магазина','programs/iskrennij-servis/index.html'),
    ('Как не обидеть коллегу критикой?','programs/feedback/index.html'),
    ('Как сказать сотруднику, что он плохо работает?','programs/feedback/index.html'),
    ('Как спокойно отказать клиенту в скидке?','programs/nego/index.html'),
    ('Как бороться с текучкой в команде?','consult.html'),
    ('Нужна замена начальника на полгода','interim.html'),
    ('Снабжение хочет взять вдвое больше товара из-за скидки','inventory.html'),
    ('Как вести базу знаний по продукту?','ai/article-knowledge.html'),
    ('Как избавиться от ежедневной рутины?','ai.html'),
    ('Почему курсы по нейросетям не работают?','ai/article-courses.html'),
    ('Каждый день свожу три файла в одну таблицу','report.html'),
    ('Надоело каждый вечер вручную собирать цифры из экселя','report.html'),
    ('После коммерческого предложения покупатели молчат','sales.html'),
    ('Что будет с моими документами?','ai/index.html'),
    ('Как вытащить задачи из созвона?','ai/article-meeting.html'),
    ('Как приготовить идеальную пасту дома?',''),
    ('Прогноз погоды в Москве на завтра',''),
]
with patch.object(index,'rank',wraps=index.rank) as rank:
    for q,key in cases:
        reply,path=platon.answer(q)
        assert path==key,(q,key,path,reply)
    assert rank.call_count>=10
    print(len(cases),'questions,',rank.call_count,'local model calls')
with patch.object(index,'rank',side_effect=AssertionError('Unexpected model request')):
    assert 'количество участников' in platon.answer('Сколько стоит NEGO?')[0]
    assert 'education.html#corporate' in platon.answer('Календарь')[0]
    draft=None
    for text in [platon.REQUEST,'У нас сложный вопрос по оплате','@example_user',platon.CONFIRM]:
        reply,_,draft,_=platon.dialogue(text,draft=draft)
    assert 'не отправлена' in reply
print('Registration, prices and calendar independent of model OK')
