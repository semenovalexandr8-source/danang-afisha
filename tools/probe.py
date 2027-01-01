import json,re,time,urllib.request,urllib.error
UA="AfishaDanangBot/1.0 (+https://semenovalexandr8-source.github.io/danang-afisha/)"
for u in ["https://xe.chotot.com/mua-ban-xe-may-da-nang","https://www.chotot.com/mua-ban-do-dien-tu-da-nang","https://www.chotot.com/mua-ban-dien-thoai-da-nang","https://www.chotot.com/mua-ban-laptop-da-nang","https://www.chotot.com/mua-ban-noi-that-do-gia-dung-khac-da-nang","https://www.chotot.com/mua-ban-do-dung-me-va-be-da-nang","https://www.chotot.com/mua-ban-tu-lanh-may-lanh-may-giat-da-nang","https://www.chotot.com/mua-ban-do-gia-dung-noi-that-cay-canh-da-nang","https://www.chotot.com/mua-ban-thoi-trang-do-dung-ca-nhan-da-nang","https://www.chotot.com/mua-ban-giai-tri-the-thao-so-thich-da-nang","https://xe.chotot.com/mua-ban-xe-dap-da-nang","https://xe.chotot.com/mua-ban-phu-tung-xe-da-nang"]:
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept-Language":"vi"}),timeout=25);s=r.read().decode("utf-8","replace")
        m=re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>',s,re.S);print("OK",r.status,r.geturl(),len(s),bool(m))
        if m:
            best=[]
            def walk(o,p=""):
                global best
                if isinstance(o,dict):
                    for k,v in o.items():walk(v,p+"."+k)
                elif isinstance(o,list):
                    if o and isinstance(o[0],dict) and "subject" in o[0]:print("  list",p,len(o));best=best or o
                    else:
                        for i,v in enumerate(o[:30]):walk(v,p+f"[{i}]")
            walk(json.loads(m.group(1)))
            if best:print("  ",json.dumps({k:v for k,v in best[min(5,len(best)-1)].items() if not re.search("phone|account|avatar|seller|name$",k)},ensure_ascii=False)[:1500])
    except urllib.error.HTTPError as e:print("ERR",e.code,u,e.headers.get("server"),e.read()[:150])
    except Exception as e:print("ERR",u,e)
    time.sleep(2)
