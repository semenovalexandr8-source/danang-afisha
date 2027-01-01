import json,time,urllib.request
import chotot as c
ads=[]
for u in (c.PAGES[0][0],c.PAGES[6][0],c.PAGES[7][0],c.PAGES[9][0],c.PAGES[1][0]):
    ads+=[(a["subject"],(a.get("body") or "")[:500]) for a in (c.page(u) or [])[:4]]
P="""Ты переводишь объявления о продаже подержанных вещей с вьетнамского на русский для русскоязычных жителей Дананга.
Марки, модели, числа и размеры не меняй. Цвета, предметы и состояние переводи. Не добавляй ничего от себя.
t: короткое естественное название товара на русском, начни с того, что это за вещь, до 70 знаков.
n: главное из описания на русском одной или двумя короткими фразами, до 150 знаков, без телефонов, адресов, имён, цены и призывов. Если описание пустое, оставь пустую строку.
Словарь: tủ mát = холодильная витрина, máy lạnh = кондиционер, xe đẩy = коляска, địu = слинг, hỏng/xác = неисправен, на запчасти, cửa ngang = фронтальная загрузка, cửa trên = вертикальная загрузка, chính chủ = продаёт владелец, biển số = номер.

Название: %s
Описание: %s"""
S={"type":"object","properties":{"t":{"type":"string"},"n":{"type":"string"}},"required":["t","n"]}
import sys
for m in sys.argv[1:]:
    t0=time.time()
    for a in ads:
        b={"model":m,"prompt":P%a,"format":S,"stream":False,"think":False,"options":{"temperature":0,"num_predict":220}}
        if m.startswith("gemma"):b.pop("think")
        try:
            o=json.load(urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/generate",json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=300))["response"]
        except Exception as e:o=repr(e)
        print("##",m,"|",a[0],"=>",o.replace("\n"," "))
    print("## время",m,round(time.time()-t0),"с на",len(ads))
