"""Фото для новых событий: берёт картинку со страницы события -> photos_auto.json. Подобранные вручную лежат в photos.json."""
import collections, html, json, re, time, urllib.parse, urllib.request

UA = {"User-Agent": "AfishaDanangBot/1.0 (+https://semenovalexandr8-source.github.io/danang-afisha/)"}
EV = json.load(open("events.json"))["events"]
HAND = json.load(open("photos.json"))
try:
    old = json.load(open("photos_auto.json"))
except (OSError, ValueError):
    old = {}
many = collections.Counter(e["u"] for e in EV)
out = {}
for e in EV:
    u, tg = e["u"], "https://t.me/" in e["u"]
    if e["id"] in HAND and not tg:
        continue
    if many[u] > 1 and not tg or not u.startswith("https://"):   # общий список событий: фото было бы не про это
        continue
    try:
        r = urllib.request.urlopen(urllib.request.Request(u.replace("/s/", "/") + ("?embed=1" if tg else ""), headers=UA), timeout=30)
        s = r.read().decode("utf-8", "replace")
    except Exception as x:
        print("не открылось", u, x)
        if e["id"] in old:
            out[e["id"]] = old[e["id"]]
        continue
    f, ex = [], 0
    if tg:
        f = [m for m in re.findall(r"tgme_widget_message_(?:photo_wrap|video_thumb)[^>]*background-image:\s*url\('(https://[^']+)'", s)][:4]
    elif "lifeofdanang.com" in u:
        for tag in re.findall(r"<img[^>]+>", s):
            tag = html.unescape(tag)
            m = re.search(r'src="(/_next/image\?url=[^"&]+)', tag)
            if m and "lod-" not in m.group(1):
                f, ex = ["https://lifeofdanang.com" + m.group(1) + "&w=1080&q=70"], int("kind of" in tag)
                break
    if not f and not tg:
        for tag in re.findall(r"<meta[^>]+>", s):
            if re.search(r'(property|name)="(og|twitter):image"', tag):
                m = re.search(r'content="([^"]+)"', tag)
                if m:
                    f = [urllib.parse.urljoin(u, html.unescape(m.group(1)))]
                    break
    f = [x for x in f if x.startswith("https://") and "logo" not in x.lower() and "/api/event-og" not in x]
    if f:
        out[e["id"]] = {"f": f, **({"x": 1} if ex else {})}
    time.sleep(1)
json.dump(out, open("photos_auto.json", "w"), ensure_ascii=False, indent=0)
print("автофото", len(out), json.dumps(out, ensure_ascii=False)[:500])
