import json,re,html,io,time,urllib.request,urllib.parse
from PIL import Image,ImageDraw
UA={'User-Agent':'AfishaDanangBot/1.0 (https://semenovalexandr8-source.github.io/danang-afisha/)'}
Q=json.load(open('tools/q.json'));R={}
def get(u):
    for n in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
        except Exception as e:time.sleep(3*(n+1));er=e
    return b''
for k,q in Q.items():
    a=dict(action='query',format='json',generator='search',gsrsearch='filetype:bitmap '+q,gsrnamespace=6,gsrlimit=6,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=960)
    try:p=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(a)))['query']['pages'].values()
    except Exception as e:R[k]=[];continue
    L=[]
    for x in sorted(p,key=lambda x:x['index']):
        i=x['imageinfo'][0];m=i.get('extmetadata',{});t=lambda z:re.sub('<[^>]+>','',html.unescape(m.get(z,{}).get('value','')))[:60].strip()
        L.append(dict(t=x['title'][5:],u=i.get('thumburl') or i['url'],p=i['descriptionurl'],l=t('LicenseShortName'),a=t('Artist')))
    R[k]=L;time.sleep(.5)
W=230;H=170;ks=list(R);N=0
for pg in range(0,len(ks),11):
    S=Image.new('RGB',(6*W,11*H),'#fff');d=ImageDraw.Draw(S)
    for r,k in enumerate(ks[pg:pg+11]):
        for c,x in enumerate(R[k][:6]):
            try:
                im=Image.open(io.BytesIO(get(x['u'].replace('/960px-','/330px-')) or get(x['u']))).convert('RGB');im.thumbnail((W-4,H-18));S.paste(im,(c*W,r*H+14))
            except Exception as e:pass
            d.text((c*W+2,r*H+1),f'{k}#{c} {x["t"][:24]}'.encode('ascii','replace').decode(),fill='black');time.sleep(.15)
    S.save(f'/tmp/out/s{pg//11}.jpg',quality=80)
json.dump(R,open('/tmp/out/o.json','w'),ensure_ascii=False)
