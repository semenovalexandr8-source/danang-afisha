import json,os,urllib.request,urllib.error
T=["Xe máy điện Yadea trắng 4000km","MÁY GIẶT TOSHIBA 10KG HỎNG","Honda SH 125i 2024 màu trắng đã sử dụng","Cửa xếp nhôm kính trắng xanh 3,2mx2,6m","RẤT ÍT DÙNG- còn mới - Địu trẻ em Aixinlu cotton và lưới xanh mint"]
h={"Authorization":"Bearer "+os.environ["GITHUB_TOKEN"],"Content-Type":"application/json","Accept":"application/vnd.github+json"}
try:
    l=json.load(urllib.request.urlopen(urllib.request.Request("https://models.github.ai/catalog/models",headers=h),timeout=30));print([(m["id"],m.get("rate_limit_tier")) for m in l][:60])
except Exception as e:print("catalog",e,getattr(e,"read",lambda:b"")()[:300])
for m in ["openai/gpt-4.1-mini","openai/gpt-4o-mini","openai/gpt-4.1"]:
    b={"model":m,"messages":[{"role":"user","content":"Переведи названия объявлений с вьетнамского на русский, верни JSON {\"r\":[...]}: "+json.dumps(T,ensure_ascii=False)}]}
    try:
        r=urllib.request.urlopen(urllib.request.Request("https://models.github.ai/inference/chat/completions",json.dumps(b).encode(),h),timeout=60);print(m,json.load(r)["choices"][0]["message"]["content"],{k:v for k,v in r.headers.items() if "limit" in k.lower()})
    except urllib.error.HTTPError as e:print(m,e.code,e.read()[:300])
    except Exception as e:print(m,e)
