import json,re,html,io,time,urllib.request,urllib.parse
from PIL import Image,ImageDraw
UA={'User-Agent':'AfishaDanangBot/1.0 (https://semenovalexandr8-source.github.io/danang-afisha/)'}
REF={'Referer':'https://semenovalexandr8-source.github.io/'}
def get(u,n=3,h=UA):
    for k in range(n):
        try:return urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u,safe=":/?&=%+~#,;@!$'()*[]"),headers=h),timeout=30).read()
        except Exception as e:er=e;time.sleep(6*(k+1) if '429' in str(e) else 1)
    print('!!',u[:110],er);return b''
J=json.load(open('tools/q.json'));M=J['M'];R={}
for i,s in J['X'].items():
    t=get('https://lifeofdanang.com/danang/'+s).decode('utf-8','replace')
    for m in re.finditer(r'<img[^>]+>',t):
        g=html.unescape(m.group(0));a=re.search(r'alt="([^"]*)"',g);u=re.search(r'src="(/_next/image[^"]+)"',g)
        if u and 'lod-' not in u.group(1):
            M[i]=dict(f=['https://lifeofdanang.com'+u.group(1)],alt=a and a.group(1));break
for k,q in J['Q'].items():
    a=dict(action='query',format='json',generator='search',gsrsearch='filetype:bitmap '+q,gsrnamespace=6,gsrlimit=6,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=960)
    try:p=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(a),5))['query']['pages'].values()
    except Exception as e:print('нет',k);R[k]=[];continue
    L=[]
    for x in sorted(p,key=lambda x:x['index']):
        i=x['imageinfo'][0];m=i.get('extmetadata',{});t=lambda z:re.sub('<[^>]+>','',html.unescape(m.get(z,{}).get('value','')))[:60].strip()
        L.append(dict(t=x['title'][5:],u=i.get('thumburl') or i['url'],p=i['descriptionurl'],l=t('LicenseShortName'),a=t('Artist')))
    R[k]=L;time.sleep(3)
cells=[]
for i,m in M.items():
    for n,f in enumerate(m['f']):
        u=f if isinstance(f,str) else f['u']
        if u.startswith('TG:'):continue
        u=re.sub(r'&(amp;)?dpl=[^&]*','',u).replace('w=3840','w=1080')
        if isinstance(f,str):m['f'][n]=u
        b=get(u,2,{**UA,**REF});cells.append((i+'#'+str(n),b,u))
for k,L in R.items():
    for c,x in enumerate(L):cells.append((k+':'+str(c),get(x['u'].replace('/960px-','/330px-')) or get(x['u']),''));time.sleep(.6)
W,H=230,170;big=[]
for pg in range(0,len(cells),48):
    S=Image.new('RGB',(6*W,8*H),'#fff');d=ImageDraw.Draw(S)
    for j,(n,b,u) in enumerate(cells[pg:pg+48]):
        x,y=j%6*W,j//6*H
        try:
            im=Image.open(io.BytesIO(b));sz=im.size;im=im.convert('RGB');im.thumbnail((W-4,H-18));S.paste(im,(x,y+14));z=f'{sz[0]} {len(b)//1000}k'
            if len(b)>700000 and u:big.append((n,len(b)//1000,u))
        except Exception as e:z='BAD'
        d.text((x+2,y+1),f'{n[:30]} {z}'.encode('ascii','replace').decode(),fill='red' if z=='BAD' else 'black')
    S.save(f'/tmp/out/s{pg//48}.jpg',quality=80)
print('БОЛЬШИЕ',big)
json.dump(dict(M=M,R=R),open('/tmp/out/o.json','w'),ensure_ascii=False)
