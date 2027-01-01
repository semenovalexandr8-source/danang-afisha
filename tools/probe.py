import re,urllib.request,html,time
UA={"User-Agent":"AfishaDanangBot/1.0 (+https://semenovalexandr8-source.github.io/danang-afisha/)","Accept-Language":"vi"}
def get(u):
    for k in range(5):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read().decode("utf-8","replace")
        except Exception as e:er=e;time.sleep(4)
    return "ОШИБКА "+str(er)
txt=lambda t:re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>"," ",re.sub("<script.*?</script>|<style.*?</style>","",t,flags=re.S))))
print("==ROBOTS",get("https://bonbanh.com/robots.txt")[:1500])
for u in ["https://bonbanh.com/quy-che-hoat-dong/","https://bonbanh.com/chinh-sach-quyen-rieng-tu/"]:
    t=txt(get(u));print("==ПРАВИЛА",u,len(t))
    for m in re.finditer(r"(?i)sao chép|thu thập|tự động|robot|bản quyền|sở hữu trí tuệ|trích dẫn|thương mại điện tử khác|sử dụng nội dung|crawler|đăng lại",t):print("  ..",t[max(0,m.start()-160):m.end()+220])
t=get("https://bonbanh.com/da-nang/oto");i=t.find('class="car-item');print("==КАРТОЧКИ",t.count('car-item'));print(re.sub(r"\s+"," ",t[i-60:i+4200]))
t=get("https://www.expat.com/en/classifieds/asia/vietnam/");print("==EXPAT",len(t),[m.start() for m in re.finditer("Da Nang|da-nang",t)][:20])
for m in list(re.finditer(r'classified',t))[:0]:pass
i=t.find("Hello Kitty");print(re.sub(r"\s+"," ",t[i-2500:i+1200]))
print(list(dict.fromkeys(re.findall(r'href="([^"]*classifieds[^"]*)"',t)))[:60])
