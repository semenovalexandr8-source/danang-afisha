import re,json,urllib.request,urllib.error,time
UA={"User-Agent":"AfishaDanangBot/1.0 (+https://semenovalexandr8-source.github.io/danang-afisha/)","Accept-Language":"vi"}
def get(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25);return r.status,r.geturl(),r.read().decode("utf-8","replace")
    except urllib.error.HTTPError as e:return e.code,u,e.read().decode("utf-8","replace")[:300]
    except Exception as e:return 0,u,str(e)
for h in ["https://bonbanh.com","https://www.oreka.vn","https://www.nhatot.com","https://www.expat.com"]:
    s,u,t=get(h+"/robots.txt");print("==ROBOTS",h,s);print("\n".join("  "+l for l in t.splitlines()[:70] if l.strip()))
for h in ["https://bonbanh.com/da-nang/oto-cu-da-qua-su-dung","https://bonbanh.com/da-nang/oto","https://bonbanh.com","https://www.oreka.vn","https://www.oreka.vn/da-nang","https://www.nhatot.com/thue-can-ho-chung-cu-da-nang","https://www.nhatot.com/thue-nha-dat-da-nang","https://www.nhatot.com/thue-phong-tro-da-nang","https://www.nhatot.com/thue-van-phong-mat-bang-kinh-doanh-da-nang","https://www.expat.com/en/classifieds/asia/vietnam/da-nang/"]:
    s,u,t=get(h);print("==СТР",s,u,len(t),"NEXT" if "__NEXT_DATA__" in t else "",re.sub(r"\s+"," ",(re.search(r"<title[^>]*>(.*?)</title>",t,re.S) or [0,""])[1])[:90])
    m=re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>',t,re.S)
    if "nhatot" in h and m:
        try:
            a=json.loads(m.group(1))["props"]["initialState"]["adlisting"]["data"]["ads"];print("  объявл",len(a),json.dumps({k:v for k,v in a[3].items() if not re.search("phone|account|avatar|seller|image|name$|body",k)},ensure_ascii=False)[:1300])
        except Exception as e:print("  ",e)
    if "bonbanh" in h or "oreka" in h:
        for l in dict.fromkeys(re.findall(r'href="([^"]*(?:quy-che|dieu-khoan|quy-dinh|terms|chinh-sach|ban-quyen|thoa-thuan|policy|policies|da-nang)[^"]*)"',t)):print("  ссылка",l[:140])
    if h.endswith("oto-cu-da-qua-su-dung"):
        i=t.find("car-item");print(re.sub(r"[ \t]+"," ",t[i-200:i+3500]))
    if h=="https://www.oreka.vn":print(re.sub(r"\s+"," ",re.sub("<script.*?</script>|<style.*?</style>","",t,flags=re.S))[:1500])
    time.sleep(1)
