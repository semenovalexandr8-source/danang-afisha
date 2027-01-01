import json,re,html,urllib.request,urllib.parse,concurrent.futures as cf
from html.parser import HTMLParser
E=json.load(open('events.json'))['events'];P=json.load(open('places.json'))['places']
U=list(dict.fromkeys(x['u'] for x in E+P))+["https://lifeofdanang.com/danang","https://lifeofdanang.com/vi/danang"]
class H(HTMLParser):
    def __init__(s,base):super().__init__();s.b=base;s.og='';s.im=[];s.h='';s.buf=None;s.lk=[];s.a=None
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='meta' and (a.get('property') or a.get('name')) in('og:image','twitter:image') and not s.og:s.og=a.get('content') or ''
        if t in('h1','h2','h3','h4','strong'):s.buf=''
        if t=='a':s.a=[urllib.parse.urljoin(s.b,a.get('href') or ''),'']
        if t=='img':
            c=[a.get(k) for k in('data-lazy-src','data-src','data-original','src')]+[(a.get(k) or '').split(',')[-1].strip().split(' ')[0] for k in('data-srcset','srcset')]
            u=next((x for x in c if x and not x.startswith('data:')),'')
            if u:s.im.append((s.h[:70],(a.get('alt') or '')[:70],urllib.parse.urljoin(s.b,u)))
            if s.a and a.get('alt'):s.a[1]+=' '+a['alt']
    def handle_endtag(s,t):
        if t in('h1','h2','h3','h4','strong') and s.buf is not None:
            if len(s.buf.strip())>2:s.h=s.buf.strip()
            s.buf=None
        if t=='a' and s.a:s.lk.append(s.a);s.a=None
    def handle_data(s,d):
        if s.buf is not None:s.buf+=d
        if s.a:s.a[1]+=d
def one(u):
    v=u+'?embed=1' if 't.me/' in u else u
    try:
        r=urllib.request.urlopen(urllib.request.Request(v,headers={'User-Agent':'Mozilla/5.0 (compatible; AfishaDanangBot/1.0; +https://semenovalexandr8-source.github.io/danang-afisha/)','Accept':'text/html'}),timeout=30);s=r.read().decode('utf-8','replace')
    except Exception as e:return u,dict(err=str(e)[:80])
    h=H(r.geturl())
    try:h.feed(s)
    except Exception as e:pass
    tg=[m for m in re.findall(r"background-image:url\('(https://[^']+)'",s)] if 't.me/' in u else []
    return u,dict(og=urllib.parse.urljoin(u,html.unescape(h.og)) if h.og else '',im=h.im,tg=tg,lk=[l for l in h.lk if re.search('lifeofdanang.com/(vi/)?danang/',l[0])] if 'lifeofdanang' in u and 'weekly' not in u else [])
O=dict(cf.ThreadPoolExecutor(5).map(one,U))
json.dump(O,open('/tmp/o.json','w'),ensure_ascii=False)
print({k:v.get('err') for k,v in O.items() if v.get('err')})
