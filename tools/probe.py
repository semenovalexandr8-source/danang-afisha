import re,urllib.request
import market as m
s=urllib.request.urlopen(urllib.request.Request("https://t.me/danang_barakholka/50000?embed=1&mode=tme",headers={"User-Agent":"Mozilla/5.0"})).read().decode()
print(len(s)); print(re.sub(r"\s+"," ",s[s.find("<body"):])[:3500])
for b in list(range(50000,140000,3000)):
    r=m.many(list(range(b,b+24))); v=[x for x in r.values() if x]
    print(b,len(v),sum(x is False for x in r.values()),v[0][0].date() if v else "")
