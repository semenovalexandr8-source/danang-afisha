import json,re,html,io,time,urllib.request,urllib.parse
from PIL import Image,ImageDraw
UA={'User-Agent':'AfishaDanangBot/1.0 (https://semenovalexandr8-source.github.io/danang-afisha/; contact via github) python-urllib'}
def get(u,n=6):
    for k in range(n):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
        except Exception as e:er=e;time.sleep(8*(k+1) if '429' in str(e) else 2)
    print('!!',u[:110],er);return b''
R={};cells=[]
for k,q in json.load(open('tools/q.json')).items():
    a=dict(action='query',format='json',generator='search',gsrsearch='filetype:bitmap '+q,gsrnamespace=6,gsrlimit=6,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=960,iiextmetadatafilter='LicenseShortName|Artist')
    for z in range(5):
        b=get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(a))
        try:p=json.loads(b)['query']['pages'].values();break
        except Exception as e:p=[];print('??',k,b[:160]);time.sleep(12)
    L=[]
    for x in sorted(p,key=lambda x:x['index']):
        i=x['imageinfo'][0];m=i.get('extmetadata',{});t=lambda z:re.sub('<[^>]+>','',html.unescape(m.get(z,{}).get('value','')))[:60].strip()
        L.append(dict(t=x['title'][5:],u=i.get('thumburl') or i['url'],p=i['descriptionurl'],l=t('LicenseShortName'),a=t('Artist')))
    R[k]=L;time.sleep(4)
for k,L in R.items():
    for c,x in enumerate(L):cells.append((k+':'+str(c),get(x['u'].replace('/960px-','/330px-'),2)));time.sleep(1)
W,H=230,170
for pg in range(0,len(cells),66):
    S=Image.new('RGB',(6*W,11*H),'#fff');d=ImageDraw.Draw(S)
    for j,(n,b) in enumerate(cells[pg:pg+66]):
        x,y=j%6*W,j//6*H
        try:im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((W-4,H-18));S.paste(im,(x,y+14));z=''
        except Exception:z='BAD'
        d.text((x+2,y+1),n+z,fill='black')
    S.save(f'/tmp/out/s{pg//66}.jpg',quality=80)
json.dump(R,open('/tmp/out/o.json','w'),ensure_ascii=False)
for u in ['https://media.solonomads.com/media/w1200/guide-hoi-an-lantern-festival-3.webp','https://media.solonomads.com/media/w800/guide-hoi-an-lantern-festival-3.webp','https://wsrv.nl/?w=900&output=webp&q=78&url=rundanang.com/wp-content/uploads/2026/07/10-scaled.png']:print('ТЕСТ',len(get(u,1)),u)
