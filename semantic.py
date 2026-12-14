"""Optional local multilingual E5 retrieval. No API, downloads or text logs."""
from functools import lru_cache
from hashlib import sha256
import os
from pathlib import Path
import threading

HASHES={
    'model.onnx':'f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193',
    'tokenizer.json':'0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39',
}

# Short descriptions of situations, not facts or additional offers.
EXAMPLES={
    'sales.html':[
        'Отправляем клиентам предложения, но в ответ тишина. Как вернуть их в переговоры?',
        'Отдел продаж теряет сделки, падает конверсия в оплату.',
        'Как выяснить, на каком этапе воронки мы теряем покупателей?'],
    'finance.html':['Настроить управленческий учёт и разобраться в прибыльности отдельных направлений.',
                    'Как планировать платежи, чтобы хватало денег на зарплату и поставщиков?'],
    'inventory.html':[
        'Поставщик даёт скидку за большой заказ. Оправданно ли увеличивать объём поставки?',
        'Деньги заморожены в товарных остатках. Склад переполнен, не хватает оборотных средств.'],
    'interim.html':['Нужен директор на несколько месяцев, пока не нашли постоянного руководителя.',
                    'Кто возьмёт на себя управление отделом на время изменений?'],
    'consult.html':['Как наладить взаимодействие отделов и перестать срывать сроки?',
                    'У нас хаос в процессах, все решения завязаны на собственнике.',
                    'Как навести порядок в бизнесе и понять причины текучести персонала?',
                    'Высокая текучка в команде, как удержать сотрудников?'],
    'report.html':['Сотрудники часами вручную сводят данные из таблиц в ежедневный отчёт.'],
    'ai.html':['Как перестать тратить время на рутинные операции и поручить их искусственному интеллекту?'],
    'ai/business.html':['Внедрение искусственного интеллекта в процессы целой компании.'],
    'ai/personal.html':['Хочу личного цифрового помощника, который поможет с моей работой.'],
    'learn.html':['Как научить коллег пользоваться нейросетями?'],
    'audit.html':['Как выбрать, какие задачи безопасно автоматизировать и где это окупится?'],
    'pilot.html':['Как проверить на одной задаче, что автоматизация сработает?'],
    'ai/article-meeting.html':['Нужно автоматически фиксировать договорённости и поручения после совещания.'],
    'ai/article-suppliers.html':['Как сопоставить условия и цены в предложениях разных поставщиков?'],
    'ai/article-knowledge.html':['Как организовать внутреннюю базу документов для умного помощника?'],
    'ai/article-courses.html':['Почему после курсов по нейросетям в работе ничего не меняется?'],
    'programs/nego/index.html':['Как отстоять цену, когда покупатель требует уступок в переговорах?'],
    'programs/feedback/index.html':['Как поговорить с подчинённым о его ошибках без обид и конфликтов?',
        'Как руководителю корректно указать сотруднику на плохие результаты?'],
    'programs/iskrennij-servis/index.html':['Покупатели недовольны грубым обслуживанием. Как научить персонал отвечать на жалобы?'],
    'programs/prodazhi-eto-sex/index.html':['Надо научить продавцов работать с возражениями покупателей и закрывать сделки.'],
    'programs/creativenost/index.html':['Как развить творческое мышление и научиться придумывать новые решения?'],
    'programs/menedzher4k/index.html':['Как научить начинающих начальников управлять людьми?'],
    'programs/executive4k/index.html':['Боюсь передавать полномочия и все делаю сам. Как делегировать ответственность?'],
}
init_lock=threading.Lock()


class Index:
    def __init__(self,root,entries):
        for file,expected in HASHES.items():
            h=sha256()
            with (root/file).open('rb') as stream:
                for block in iter(lambda:stream.read(1048576),b''):
                    h.update(block)
            if h.hexdigest()!=expected: raise ValueError('Unexpected E5 file digest')
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
        self.np=np
        self.tokenizer=Tokenizer.from_file(str(root/'tokenizer.json'))
        self.tokenizer.enable_truncation(max_length=128)
        self.tokenizer.enable_padding(pad_id=1,pad_token='<pad>')
        config=ort.SessionOptions()
        config.intra_op_num_threads=2
        self.session=ort.InferenceSession(str(root/'model.onnx'),config,providers=['CPUExecutionProvider'])
        self.keys=[key for key,_ in entries]
        docs=['passage: '+text for _,text in entries]
        self.matrix=np.concatenate([self.encode(docs[i:i+12]) for i in range(0,len(docs),12)])

    def encode(self,texts):
        np=self.np
        batch=self.tokenizer.encode_batch(texts)
        ids=np.array([x.ids for x in batch],dtype=np.int64)
        mask=np.array([x.attention_mask for x in batch],dtype=np.int64)
        hidden=self.session.run(None,dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids)))[0]
        pooled=(hidden*mask[:,:,None]).sum(axis=1)
        return pooled/np.maximum(np.linalg.norm(pooled,axis=1,keepdims=True),1e-12)

    def rank(self,text):
        scores=self.matrix@self.encode(['query: '+text])[0]
        ranked={}
        for i in scores.argsort()[::-1]:
            ranked.setdefault(self.keys[i],float(scores[i]))
        return list(ranked.items())


@lru_cache(maxsize=1)
def load(entries):
    return Index(Path(os.environ['GALAY_E5_DIR']),entries)


def build(root,pages,questions,clean):
    import re
    entries=[(path,t) for path,values in EXAMPLES.items() if path in pages for t in values]
    for path in sorted(pages):
        heading=re.search('<h1.*?</h1>',(root/path).read_text(),re.S)
        if heading: entries.append((path,clean(heading[0])))
    entries.extend(('faq:'+q,q) for q in questions)
    with init_lock:
        return load(tuple(entries))
