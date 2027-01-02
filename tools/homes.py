"""Жильё в аренду -> homes.json: канал @DaNangRentAFlat, объявления людей из чатов Дананга и открытые страницы Nhà Tốt.
Имена, телефоны и ссылки на личные чаты не сохраняются: в приложении стоит ссылка на исходное объявление. Фото показываются с сервера источника."""
import datetime as dt, html, json, re, sys, time, urllib.error, urllib.request, urllib.robotparser
import market as m

OUT, CH = "homes.json", "DaNangRentAFlat"
CHATS = ["danang_barakholka", "ads_danang", "danangchat_ask", "danang_chat_znakomstva", "danang_family", "LiveDanang", "svoi_danang", "vse_svoi_danang", "Vietnam_Chat_Relax"]
CH_DAYS, CHAT_DAYS, NT_DAYS, CH_MAX, VER = 7, 21, 4, 220, 1
UA = "AfishaDanangBot/1.0 (+https://semenovalexandr8-source.github.io/danang-afisha/)"
TZ = dt.timezone(dt.timedelta(hours=7))
NOW = dt.datetime.now(TZ)
N = "https://www.nhatot.com/thue-"
PAGES = [N + k + q + "-da-nang" for k in ("can-ho-chung-cu", "nha-dat", "phong-tro") for q in ("", "-quan-son-tra", "-quan-ngu-hanh-son", "-quan-hai-chau")]
# район приложения, русское название, признаки в тексте (по порядку: сначала точные)
AREAS = [("south", "Хоа Хай", r"ho[aà] h[aả]i|fpt|хоа хай"), ("south", "Кам Ле", r"c[aẩ]m l[eệ]|ho[aà] xu[aâ]n|khu[eê] trung|кам ле|хоа суан"),
         ("beach", "Кхюе Ми", r"khu[eê] m[yỹ]|кхуе ми"), ("beach", "Ми Ан", r"m[yỹ] [aà]n|an th[uư][oợ]ng|my da|m[yỹ] đa|ан тхыонг|антхыонг|ми ан\b|миан\b"),
         ("sontra", "Сон Ча", r"s[oơ]n ?tr[aà]|an h[aả]i|ph[uư][oơớ]c m[yỹ]|m[aâ]n th[aá]i|th[oọ] quang|n[aạ]i hi[eê]n|m[yỹ] kh[eê]|сон ?ча|шон ?ча|сонтра|монки|monkey|ми ?кхе|ан хай"),
         ("beach", "Нгу Хань Сон", r"ng[uũ] h[aà]nh s[oơ]n|нгу ?хань"),
         ("center", "Хай Чау", r"h[aả]i ?ch[aâ]u|хай ?чау|hoa cuong|h[oò]a c[uư][oờ]ng|thu[aậ]n ph[uư][oớ]c"), ("center", "Тхань Кхе", r"thanh kh[eê]|тхань ?кхе"),
         ("other", "Льен Чьеу", r"li[eê]n chi[eể]u|льен ?чьеу"), ("other", "Хойан", r"h[oộ]i an|хойан|хой ан")]
DIST = {"Sơn Trà": ("sontra", "Сон Ча"), "Ngũ Hành Sơn": ("beach", "Нгу Хань Сон"), "Hải Châu": ("center", "Хай Чау"), "Thanh Khê": ("center", "Тхань Кхе"),
        "Cẩm Lệ": ("south", "Кам Ле"), "Liên Chiểu": ("other", "Льен Чьеу"), "Hòa Vang": ("other", "Хоа Ванг")}


def area(t):
    return next(((r, n) for r, n, x in AREAS if re.search(x, t.lower())), ("", ""))


def beds(n):
    return "студия" if n == 0 else f"{n} {'спальня' if n == 1 else 'спальни' if n < 5 else 'спален'}"


def money(t):
    """цена за месяц в донгах, с какой начинается, и больше ли одной"""
    low = t.lower().replace("\xa0", " ")
    num = r"(\d+(?:[.,]\d{3})+|\d+(?:[.,]\d{1,2})?)"
    for rx, k in ((num + r"(?:\s*[-–]\s*" + num + r")?\s*(?:million|mil\b|mln|млн|миллион\w*|лям\w*|tr\b|triệu|м\b|m\b(?!2))", 1e6),
                  (num + r"(?:\s*[-–]\s*" + num + r")?\s*(?:vnd|донг\w*|đ|₫|внд)", 1), (r"(?<!\d)(\d{1,2}(?:[., ]\d{3}){2}|\d{7,8})(?!\d)()", 1),
                  (r"\$\s*" + num + r"()", 26000), (num + r"(?:\s*[-–]\s*" + num + r")?\s*(?:usd|\$|доллар)", 26000)):
        for g in re.finditer(rx, low):
            if re.search(r"(?:депозит|залог|deposit)\D{0,15}$", low[:g.start()]):
                continue
            s = g.group(1)
            x = float(re.sub(r"[., ]", "", s)) if re.fullmatch(r"\d+(?:[., ]\d{3})+|\d{7,8}", s) else float(s.replace(",", "."))
            x = x if x >= 1e6 else x * k
            if 1.5e6 <= x <= 3e8:
                return round(x), bool(g.group(2))
    return None, False


def pr(v, more=False):
    return ("от " if more else "") + f"{v/1e6:.4g}".replace(".", ",") + " млн ₫ в месяц" if v else ""


EXTRA = [("бассейн", r"\bpool\b|бассейн"), ("спортзал", r"\bgym\b|спортзал|тренаж"), ("можно с питомцами", r"(?<!no )(?<!not )pet[- ]?friendly|pets? (?:ok|allowed)|можно с (?:питомц|животн)"),
         ("балкон", r"balcony|балкон"), ("лифт", r"elevator|\blift\b|(?<!без )лифт\b"), ("уборка", r"clean\w* \d|уборк")]
extra = lambda t: [n for n, x in EXTRA if re.search(x, t.lower())]


def feed(s):
    """сообщения из ленты t.me/s/канал"""
    out = []
    for b in re.split(r'(?=<div class="tgme_widget_message_wrap)', s)[1:]:
        i, d = re.search(r'data-post="[^"/]+/(\d+)"', b), re.search(r'<time[^>]*datetime="([^"]+)"', b)
        if not i or not d:
            continue
        t = re.search(r'<div class="tgme_widget_message_text js-message_text"[^>]*>(.*?)</div>', b, re.S)
        t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", t.group(1)))).strip() if t else ""
        ph = [html.unescape(x) for x in re.findall(r"tgme_widget_message_(?:photo_wrap|video_thumb)[^>]*background-image:\s*url\(['\"]?(https://[^'\")]+)", b)]
        out.append((int(i.group(1)), dt.datetime.fromisoformat(d.group(1)), t, list(dict.fromkeys(ph))[:8]))
    return out


def load(u, ua="Mozilla/5.0"):
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": ua, "Accept-Language": "vi"}), timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            err = e; time.sleep(3 * (n + 1))
    print("::warning::не открылось", u, err)


def chan(i, d, t, ph):
    """пост канала по шаблону: Type, Rooms, Square meters, Address, Distance to the sea, Price..."""
    f = lambda k: (re.search(rf"(?im)^.{{0,6}}{k}[^:\n]*:\s*(.+)$", t) or [0, ""])[1].replace("#", "").replace("_", " ").strip(" .,")
    head = t.split("\n")[0]
    cost = f("Price")
    v, more = money(cost)
    if not v or re.search(r"(?i)\b(?:rented|not available|closed)\b", head) or re.search(r"(?i)office|shop|restaurant|hostel|business", f("Type") + " " + head):
        return None
    rooms = (f("Rooms") or head).lower()
    b = 0 if "studio" in rooms else next((int(x) for x in re.findall(r"(\d+)\s*-?\s*(?:bed|br\b)", rooms)), None)
    if b is None:
        g = re.match(r"\D{0,3}(\d)\b", rooms); b = int(g.group(1)) if g else 0 if "studio" in head.lower() else None
    typ = (f("Type") + " " + head).lower()
    what = "Вилла" if "villa" in typ else "Дом" if re.search(r"\bhouse\b", typ) and "apartment" not in typ else "Квартира"
    sz = re.search(r"(\d{2,4})", f("Square")); sz = int(sz.group(1)) if sz else None
    addr = f("Address")
    r, name = area(" ".join((head, f("District"), addr)))
    sea = re.search(r"(\d+(?:[.,]\d+)?)\s*(km|m)\b", f("Distance").lower())
    mn = re.search(r"(\d+)\s*(month|year|m\b)", f("Minimum").lower())
    free = f("Free").lower()
    note = [x for x in (addr and re.sub(r"(?i)\s+(?:street|str\.?|st\.?)$", "", addr)[:60], sea and f"до моря {sea.group(1)} {'км' if sea.group(2)=='km' else 'м'}",
                        mn and "аренда от " + (("года" if mn.group(1) == "1" else mn.group(1) + " лет") if mn.group(2) == "year" else f"{mn.group(1)} месяц" + ("а" if mn.group(1) == "1" else "ев")),
                        "свободна сейчас" if re.match(r"now|available|immed", free) else "") if x] + extra(t)
    return mk(f"r{i}", f"https://t.me/{CH}/{i}", "Канал DaNangRentAFlat", what, b, sz, r, name, ", ".join(note), v, more, ph, d)


def mk(i, u, s, what, b, sz, r, name, n, v, more, ph, d, t=""):
    title = t or ", ".join(x for x in (("Студия" if b == 0 and what == "Квартира" else what), beds(b) if b else "", f"{sz} м²" if sz else "") if x)
    return dict(id=i, k="home", t=title, n=n[:1].upper() + n[1:], a=name, r=r, b=b, m=sz, w=what, p=pr(v, more), v=v, f=ph, s=s, u=u, d=d.astimezone(TZ).date().isoformat(), ts=int(d.timestamp()))


HOME = r"квартир|апартамент|апарт\b|студи[юяи]\b|\b[1-4] ?br\b|\b[1-4] ?bedroom|\bstudio\b|вилл[аыу]\b|комнат[ауы]\b|жиль[её]|таунхаус|\bдом(?:ик)?\b"
OFFER = r"\bсда(?:м|ю|[её]м|[её]тся|ются)\b|переда(?:м|ю|[её]м|[её]тся)\b|пересда|освобожда|субаренд|нов(?:ых|ого) (?:жильц|арендатор)|for rent|ищ(?:у|ем) (?:сосед|жильц|арендатор|кто заедет)|можно заезжать|сдач[аи]|(?:у нас|у меня) есть (?:\w+ )?(?:студи|квартир|апарт|комнат)"
WANT = r"^\W*(?:всем привет|привет\w*|добрый день|здравствуйте)?[\s,.!)]*(?:ищу|ищем|сниму|снимем|нуж[е]?н[аоы]?|подскажите|посоветуйте|кто[- ])"
NOHOME = r"риэлтор|риелтор|агентств|подбер[уе]|подбор (?:кварт|жил|вари)|помога[юе]|услуг|байк\w* в аренд|аренда (?:байк|мото|авто)|лагер|ретрит|вечеринк|экскурси|маникюр|массаж|посуточн|за сутки|/сутки|в сутки|хостел|продам|продаю|продается|продаётся|обмен валют|usdt|косметолог|фотосесс"
TOWN = r"нячанг|nha trang|фукуок|phu quoc|хошимин|сайгон|ho chi minh|ханой|hanoi|муйне|далат|вунгтау"
DN = r"дананг|da ?nang|đà nẵng"


def chat(g, i, d, t, ph):
    low = t.lower()
    if len(t) < 60 or not re.search(HOME, low) or not re.search(OFFER, low) or re.search(WANT, low) and not re.search(r"ищ(?:у|ем) (?:сосед|жильц|арендатор|нов)", low[:160]):
        return None
    if re.search(NOHOME, low) or re.search(m.SOLD, low) or re.search(r"уже сдан|сдано\b|сдана\b", low) or re.search(r"эскорт|18\+|каннаб|марихуан", low):
        return None
    r, name = area(t)
    if re.search(TOWN, low) and not re.search(DN, low) and not name or g == "Vietnam_Chat_Relax" and not (re.search(DN, low) or name):
        return None
    v, more = money(t)
    if not v and not ph:
        return None
    b = 0 if re.search(r"студи[юяи]|\bstudio\b", low) else None
    q = re.search(r"\b([1-4]) ?(?:br\b|bed|спальн|-?\s*комнатн|-?х комнатн)", low)
    b = int(q.group(1)) if q else 2 if re.search(r"двушк|двухкомн|две спальн|двумя спальн", low) else 1 if b is None and re.search(r"однушк|однокомн|одной спальн|отдельн\w+ спальн", low) else b
    sz = re.search(r"(\d{2,3})\s*(?:м2|м²|m2|m²|кв|квадрат)", low); sz = int(sz.group(1)) if sz else None
    kv = re.search(r"квартир|апарт|студи|\bbr\b|\dbr|studio", low)
    what = "Вилла" if re.search(r"вилл", low) and not kv else "Комната" if re.search(r"(?:сда\w+|ищ\w+ сосед\w*)[^.\n]{0,30}(?:комнат[ауы]\b|в )", low) and not re.search(r"(?:сда\w+)[^.\n]{0,25}(?:квартир|апарт|студи)", low) and re.search(r"комнат[ауы]\b", low) else "Дом" if re.search(r"\bдом\b|таунхаус", low) and not kv else "Квартира"
    txt = " ".join(x.rstrip(".") + "." for x in m.clean(t))
    txt = txt if len(txt) <= 260 else txt[:260].rsplit(" ", 1)[0].rstrip(" ,.;:-") + "…"
    return mk(f"g{g}-{i}", f"https://t.me/{g}/{i}", {"danang_barakholka": "Дананг барахолка", "ads_danang": "Объявления Дананга", "danang_family": "Дананг Чат"}.get(g, "Чат @" + g), what, b, sz, r, name, txt, v, more, ph[:8], d)


def nhatot():
    rp = urllib.robotparser.RobotFileParser()
    s = load("https://www.nhatot.com/robots.txt", UA)
    if not s:
        return None
    rp.parse(s.splitlines()); got, ok = {}, 0
    for u in PAGES:
        if not rp.can_fetch("AfishaDanangBot", u):
            print("::warning::закрыто правилами сайта", u); continue
        s = load(u, UA); time.sleep(2)
        try:
            ads = json.loads(re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', s or "", re.S).group(1))["props"]["initialState"]["adlisting"]["data"]["ads"]
        except (AttributeError, KeyError, ValueError, TypeError) as e:
            print("::warning::не разобрал", u, e); continue
        ok += 1
        for a in ads:
            sub, v, lid, cat = (a.get("subject") or ""), a.get("price") or 0, a.get("list_id"), a.get("category")
            if not lid or a.get("type") != "u" or a.get("region_v2") != 3017 or cat not in (1010, 1020, 1050) or not 1.2e6 <= v <= 3e8:
                continue
            if re.search(r"(?i)mặt bằng|kinh doanh|văn phòng|\bkho\b|sang nhượng|sang quán|nguyên khách sạn|cần thuê|cần tìm|ở ghép|ký túc", sub):
                continue
            ago = a.get("date") or ""
            g = re.search(r"(\d+) (ngày|tuần|tháng)", ago)
            d = NOW - dt.timedelta(days=int(g.group(1)) * {"ngày": 1, "tuần": 7, "tháng": 30}[g.group(2)] if g else 1 if "hôm qua" in ago else 0)
            if a.get("list_time"):
                d = dt.datetime.fromtimestamp(a["list_time"] / 1000, TZ)
            if d < NOW - dt.timedelta(days=30):
                continue
            r, name = DIST.get(re.sub(r"^(Quận|Huyện|Thành phố)\s*", "", a.get("area_name") or ""), ("", ""))
            ward = a.get("ward_name") or ""
            if name == "Нгу Хань Сон":
                r, name = ("south", "Хоа Хай") if re.search(r"(?i)h[oò][aà] h[aả]i", ward) else ("south", "Хоа Куи") if re.search(r"(?i)qu[yý]", ward) else ("beach", "Ми Ан") if re.search(r"(?i)m[yỹ] an", ward) else ("beach", "Кхюе Ми") if re.search(r"(?i)khu[eê]", ward) else (r, name)
            b = a.get("rooms") or None
            b = 0 if cat == 1010 and (b or 1) == 1 and re.search(r"(?i)studio", sub) else b
            what = {1010: "Квартира", 1020: "Вилла" if re.search(r"(?i)biệt thự|villa", sub) else "Дом", 1050: "Комната"}[cat]
            par = {x.get("id"): x.get("value") or "" for x in a.get("params") or []}
            fur = par.get("furnishing_sell") or par.get("furnishing_rent") or ""
            street = re.sub(r"(?i)^đường\s+", "", re.sub(r"(?<!\d)0\d{8,10}(?!\d)", "", a.get("street_name") or "")).strip(" ,.-")[:50]
            low = sub.lower() + " " + (a.get("body") or "").lower()
            dep = a.get("deposit") or 0
            note = [x for x in (a.get("pty_project_name") or "", street if street.lower() != (a.get("pty_project_name") or "").lower() else "",
                                "дорогая мебель" if "cao cấp" in fur else "с мебелью" if "đầy đủ" in fur else "без мебели" if "trống" in fur else "",
                                "бассейн" if "hồ bơi" in low else "", "балкон" if "ban công" in low else "", "лифт" if "thang máy" in low else "",
                                "залог " + pr(dep).replace(" в месяц", "") if 1e6 <= dep <= 3e8 else "") if x]
            sz = a.get("size"); sz = int(sz) if sz and 8 <= sz <= 1000 else None
            ph = [i for i in dict.fromkeys(max([z.get("image") or "" for z in a.get("image_thumbnails") or []], [z if isinstance(z, str) else "" for z in a.get("images") or []], key=len)) if i.startswith("https://cdn.chotot.com/")][:8] or [i for i in [a.get("image")] if i]
            got[f"n{lid}"] = {**mk(f"n{lid}", f"https://www.nhatot.com/{lid}.htm", "Nhà Tốt", what, b, sz, r, name, ", ".join(note), v, False, ph, d), "seen": NOW.date().isoformat()}
        print(u.split("/thue-")[1], len(ads), "всего", len(got))
    return got if ok else None


def main():
    try:
        old = json.load(open(OUT))
        old = old if old.get("ver") == VER else {}
    except (OSError, ValueError):
        old = {}
    last, was, items = old.get("last", {}), {x["id"]: x for x in old.get("items", [])}, {}
    # 1. канал аренды: новые посты из ленты, старые перечитываем, чтобы убрать удалённые
    lim, top, before, pages = NOW - dt.timedelta(days=CH_DAYS), last.get(CH, 0), None, 0
    new, big = {}, top
    while pages < 260:
        s = load(f"https://t.me/s/{CH}" + (f"?before={before}" if before else "")); pages += 1
        ms = feed(s or "")
        if not ms:
            break
        for x in ms:
            new[x[0]] = x
        big = max(big, max(x[0] for x in ms)); lo = min(x[0] for x in ms)
        if lo <= top or ms[0][1] < lim or len({x[2] for x in new.values()}) > CH_MAX * 1.1 or before is not None and lo >= before:
            break
        before = lo; time.sleep(.4)
    print("канал: страниц", pages, "постов", len(new)); last[CH] = big
    m.GROUP = CH
    ids = [int(k[1:]) for k in was if k[0] == "r" and int(k[1:]) not in new]
    for i, v in m.many(ids).items():
        if v is False:
            items[f"r{i}"] = was[f"r{i}"]
        elif v:
            new[i] = (i, *v)
    miss = []
    for i, d, t, ph in new.values():
        x = chan(i, d, t, ph[:8]) if d >= lim and t else None
        if x:
            items[x["id"]] = x
        elif t and d >= lim:
            miss.append(f"{i} " + " / ".join(t.split("\n"))[:200])
    print("канал: квартир", len(items), "не разобрано", len(miss)); print("\n".join(miss[:12]))
    # 2. чаты: только предложения жилья
    lim = NOW - dt.timedelta(days=CHAT_DAYS)
    for g in CHATS:
        m.GROUP, got = g, {}
        if last.get(g):
            lo, quiet = last[g], 0
            while quiet < 240:
                part = m.many(list(range(lo + 1, lo + 61))); got.update(part); lo += 60
                quiet = 0 if any(part.values()) else quiet + 60
        else:
            lo, step = 1, 1 << 19
            while step >= 256:
                if any(m.many([lo + step + o for o in (0, 1, 2, 3, 30, 31, 32, 60, 61, 120, 121, 240, 241)]).values()):
                    lo += step
                step >>= 1
            i, stop = lo + 600, max(0, lo - (2600 if g == CHATS[0] else 900))
            while i > stop:
                part = m.many(list(range(max(1, i - 99), i + 1))); got.update(part); i -= 100
                ds = [v[0] for v in part.values() if v]
                if ds and max(ds) < lim:
                    break
        got.update(m.many([int(k.rsplit("-", 1)[1]) for k in was if k.startswith(f"g{g}-") and int(k.rsplit("-", 1)[1]) not in got]))
        live = [i for i, v in got.items() if v]
        last[g] = max(live + [last.get(g, 0)]); n = 0
        for i, v in got.items():
            k = f"g{g}-{i}"
            if v is False and k in was:
                items[k] = was[k]
            elif v and v[0] >= lim:
                x = chat(g, i, *v)
                if x:
                    items[k] = x; n += 1
        print(g, "последнее", last[g], "прочитано", len(live), "жильё", n, dt.datetime.now(TZ).time().isoformat()[:8])
    # 3. Nhà Tốt
    nt = nhatot()
    items.update(nt or {})
    edge = (NOW - dt.timedelta(days=NT_DAYS)).date().isoformat()
    for k, x in was.items():
        if k[0] == "n" and x.get("seen", "") >= edge:
            items.setdefault(k, x)
    # повторы: одно и то же объявление выкладывают много раз, оставляем свежее
    out, seen, cnt = [], set(), 0
    for x in sorted(items.values(), key=lambda x: -x["ts"]):
        key = re.sub(r"\W+", "", x["n"].lower())[:90] if x["id"][0] == "g" else (x["t"], x["n"][:40].lower(), x["v"])
        if key in seen or x["id"][0] == "r" and (cnt := cnt + 1) > CH_MAX:
            continue
        seen.add(key); out.append(x)
    if len(out) < 20:
        sys.exit("::error::Слишком мало квартир, файл не меняю.")
    json.dump({"updated": NOW.isoformat()[:16], "ver": VER, "last": last, "items": out}, open(OUT, "w"), ensure_ascii=False, indent=0)
    c = lambda q: sum(x["id"][0] == q for x in out)
    print("всего", len(out), "канал", c("r"), "чаты", c("g"), "Nhà Tốt", c("n"), "с фото", sum(bool(x["f"]) for x in out), "без района", sum(not x["a"] for x in out), "без комнат", sum(x["b"] is None and x["w"] != "Комната" for x in out))
    for x in [x for x in out if x["id"][0] == "g"] + [x for x in out if x["id"][0] == "r"][::9] + [x for x in out if x["id"][0] == "n"][::8]:
        print(x["u"], "|", x["d"], "|", x["a"], "|", x["t"], "|", x["p"], "|", x["n"][:200])


if __name__ == "__main__":
    main()
