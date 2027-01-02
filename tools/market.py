"""Собирает свежие объявления о продаже из публичной группы @danang_barakholka в market.json.
Контакты и имена продавцов не сохраняются: в приложении стоит ссылка на исходное сообщение."""
import concurrent.futures as cf, datetime as dt, html, json, os, re, sys, time, urllib.error, urllib.request

GROUP, OUT, DAYS, START, MAX = "danang_barakholka", "market.json", 14, 174000, 9000
VER = 2                                       # поменять, если изменились правила разбора: база соберётся заново
NOW = dt.datetime.now(dt.timezone.utc)
OLD = NOW - dt.timedelta(days=DAYS)
KEEP = None                                   # словарь: сюда складываются сами страницы, если они нужны (см. ours.py)


def get(i):
    """(дата, текст, фото), None если сообщения нет, False если страница не загрузилась"""
    req = urllib.request.Request(f"https://t.me/{GROUP}/{i}?embed=1&mode=tme", headers={"User-Agent": "Mozilla/5.0"})
    for n in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                s = r.read().decode("utf-8", "replace")
            break
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(2 + 4 * n)
    else:
        return False
    if KEEP is not None:
        KEEP[i] = s
    d = re.search(r'<time[^>]*datetime="([^"]+)"', s)
    if "tgme_widget_message_error" in s or not d:
        return None
    t = re.search(r'<div class="tgme_widget_message_text js-message_text"[^>]*>(.*?)</div>', s, re.S)
    t = re.sub(r"<br\s*/?>", "\n", t.group(1)) if t else ""
    ph = []
    for tag in re.findall(r"<[^>]*tgme_widget_message_(?:photo_wrap|video_thumb)[^>]*>", s):
        m = re.search(r"background-image:\s*url\(['\"]?(https://[^'\")]+)", html.unescape(tag))
        if m and m.group(1) not in ph:
            ph.append(m.group(1))
    return dt.datetime.fromisoformat(d.group(1)), html.unescape(re.sub(r"<[^>]+>", "", t)).strip(), ph[:10]


def many(ids):
    with cf.ThreadPoolExecutor(10) as ex:
        return dict(zip(ids, ex.map(get, ids)))


def alive(i):
    """в группе много удалённых сообщений, поэтому смотрим несколько участков подряд"""
    return any(any(many(list(range(i + o, i + o + 24))).values()) for o in (0, 120, 400, 900, 1800))


def last_id(lo):
    while alive(lo + 1500):
        lo += 1500
    hi = lo + 1500 + 1824                     # дальше сообщений нет
    while hi > lo:                            # идём назад до первого живого
        if any(many(list(range(hi - 47, hi + 1))).values()):
            return hi
        hi -= 48
    return lo


KINDS = [
    ("bike", r"байк|скутер|мотоцикл|мопед|honda|хонд|yamaha|ямах|vision|air ?blade|\bpcx\b|\bnvx\b|\bvario\b|exciter|suzuki|vespa|веспа|\bsym\b|электробайк|электроскутер|\bшлем"),
    ("tech", r"iphone|айфон|ipad|айпад|macbook|макбук|ноутбук|laptop|samsung|xiaomi|телефон|смартфон|наушник|airpods|колонк|монитор|телевизор|\bтв\b|камер|gopro|объектив|дрон|\bdji\b|playstation|\bps ?[45]\b|xbox|nintendo|принтер|роутер|клавиатур|мышк|планшет|зарядк|power ?bank|пауэрбанк|микрофон|watch|часы|видеокарт|системн\w+ блок|компьютер|kindle|электронн\w+ книг|проектор|фотоаппарат|стабилизатор"),
    ("home", r"холодильник|стиральн|кондиционер|вентилятор|осушител|очистител|пылесос|блендер|мультивар|микроволнов|аэрогрил|кофемашин|кофевар|чайник|утюг|отпариват|плит[аук]|духовк|диван|кроват|матрас|стол\b|стул|кресл|шкаф|тумб|полк|комод|зеркал|лампа|светильник|посуд|сковород|кастрюл|одеял|подушк|постельн|сушилк|ковер|ковёр|мебел|фен\b"),
    ("kids", r"детск|ребен|ребён|коляск|автокресл|игрушк|подгузник|памперс|малыш|манеж|lego|лего|для мальчик|для девоч|самокат"),
    ("sport", r"велосипед|с[её]рф|\bсап\b|гантел|гир[яи]|штанг|тренаж|коврик|йог|ракетк|теннис|падел|лыж|мяч|палатк|рюкзак|чемодан|ласты|маск[аи] для|дорожк|скейт|ролик|боксерск|боксёрск|перчатк"),
    ("wear", r"плать|свитшот|джерси|ш[лё]*[её]п|топ\b|лосин|легинс|футболк|джинс|куртк|кроссовк|обув|туфл|босонож|сандал|ботин|сапог|юбк|рубашк|брюк|шорт|купальник|сумк|одежд|пиджак|костюм|худи|свитер|birkenstock|nike|adidas|zara|очки|украшен|кольцо|серьг"),
]
HARD = r"пересда|апарт|\b\d ?br\b|bedroom|usdt|обмен\w* (?:валют|денег)|казино|пептид|peptide|эскорт|18\+|виагр|каннаб|марихуан|вейп|сигарет|табак|кальян|оружи|лекарств|алкогол|щен[ок]|puppy|кот[её]нк"
ASK = r"кто.?(?:нибудь|то)\W+(?:\w+\W+){0,3}(?:прода|отда)|^\W*(?:куплю|ищу|ищем|купим|нужн?[аоы]?|меняю)\b"
NOSALE = r"\bкуплю\b|\bищу\b|\bищем\b|\bкупим\b|\bнужен\b|\bнужна\b|\bнужны\b|приму в дар|\bсдам\b|\bсда[её]тся\b|\bсдаю\b|аренд|\bв рент|прокат|обмен\w* (?:валют|денег|руб|usdt)|\busdt\b|ваканси|требу[ею]тся|маникюр|массаж|такси|трансфер|доставк\w+ (?:еды|из)|визаран|\bвиз[аыу]\b|экскурси|услуг|запис[ьи] на|оптом|поставщик|казино|ставк\w+ на|заработ|доход|подработ|кто.?нибудь|подскажите|эскорт|18\+|виагр|каннаб|марихуан|вейп|электронн\w+ сигарет|\bhqd\b|оружи|лекарств|таблет|алкогол|квартир|апартамент|вилл[аыу]"
SOLD = r"\bпродан[оаы]?\b|\bsold\b|неактуальн|не актуальн|забронирован"
PRICE = r"(?<![\d.,])(\d{1,3}(?:[ .,]\d{3}){1,3}|\d+(?:[.,]\d+)?)\s*(миллион\w*|млн|mln|million|mil\b|лям\w*|тыс\w*|тысяч\w*|[kкKК]\b|т\.?(?=\s*д|\b)|vnd|внд|донг\w*|dong|đ|₫|d\b|\$|usd|доллар\w*|₽|руб\w*|м\b|m\b|tr\b)(?:\s*(?:vnd|внд|донг\w*|₫|đ))?(?!\.?\s*(?:км|km|цикл|/|мач|mah))"


def show(x):
    return f"{x/1e6:.4g}".replace(".", ",") + " млн ₫" if x >= 1e6 else f"{x/1e3:.4g}".replace(".", ",") + " тыс. ₫"


def prices(t):
    found = []
    for m in re.finditer(PRICE, t, re.I):
        raw, u = m.group(1), m.group(2).lower()
        if re.search(r"(?i)пробег\D{0,12}$|одометр\D{0,12}$|брал\w*\D{0,25}$|покупал\w*\D{0,25}$|куплен\w*\D{0,25}$|нов\w+ сто\w+\D{0,12}$|залог\D{0,12}$", t[:m.start()]):
            continue
        grouped = re.fullmatch(r"\d{1,3}(?:[ .,]\d{3})+", raw)
        x = float(re.sub(r"[ .,]", "", raw) if grouped else raw.replace(",", "."))
        if u in ("$", "usd") or u.startswith("доллар"):
            found.append((x * 25000, f"{x:g} $")); continue
        if u == "₽" or u.startswith("руб"):
            found.append((x * 300, f"{x:,.0f} ₽".replace(",", " "))); continue
        if u in ("м", "m") and (x < 1.2 or x > 90 or re.search(r"(?i)(длин|высот|ширин|около|метр)\w*\D{0,14}$", t[:m.start()])):
            continue
        if u[:2] in ("ми", "мл", "ml", "mi", "ля", "tr") or u in ("м", "m"):
            x *= 1e6 if x < 1e4 and not grouped else 1
        elif (u[:2] == "ты" or u[0] in "kкт") and x < 1e5:
            x *= 1e3
        if 10000 <= x <= 3e9:
            found.append((x, show(x)))
    if not found:                             # «1.500.000» без названия валюты
        for m in re.finditer(r"(?<![\d.,+])\d{1,3}(?:[ .,]\d{3}){0,2}[ .,]000(?!\d|\s*(?:км|km))", t):
            x = float(re.sub(r"\D", "", m.group(0)))
            if 10000 <= x <= 3e9:
                found.append((x, show(x)))
    return found


def price(t):
    many_items = len(re.findall(r"(?m)^\W*\d{1,2}\s*[.)\u20e3\ufe0f]", t)) > 1
    named = [] if many_items else [q for m in re.finditer(r"(?i)(?:цена|стоимость|price|прошу)\b[^\n\d]{0,25}([^\n]{1,40})", t) for q in prices(m.group(1))[:1]]
    found = named or prices(t)
    if not found:
        return ("даром", 0) if re.search(r"(?i)отда[мю]\w* (?:\w+ )?(?:даром|бесплатно)|\bдаром\b|бесплатно|за (?:шоколадк|донат|кокос)", t) else ("", None)
    if not many_items:                        # у одной вещи мелкие суммы рядом с крупной — не её цена
        top = max(found)[0]
        found = [f for f in found if f[0] >= top / 8] if top >= 3e6 else found
    lo = min(found)
    return ("от " if len({f[1] for f in found}) > 1 else "") + lo[1], round(lo[0])


def clean(t):
    t = re.sub(r"https?://\S+|t\.me/\S+|@\w+|#\w+", " ", t)
    t = re.sub(r"\+\d[\d\s().-]{8,}\d|(?<!\d)0\d{2,3}[\s.-]?\d{3}[\s.-]?\d{3,4}(?!\d)|(?<!\d)84[\s.-]?\d{2,3}[\s.-]?\d{3}[\s.-]?\d{3,4}(?!\d)|(?<!\d)8[\s(-]*9\d{2}[\s)-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}(?!\d)", " ", t)
    t = re.sub(r"[\U0001F000-\U0001FFFF\u2190-\u2BFF\uFE0F\u200b\u200d\u20e3\u203c]", " ", t)
    lines = [re.sub(r"\s+", " ", x).strip(" -–—•*·:.,!|(") for x in t.split("\n")]
    return [x for x in lines if re.search(r"\w{2}", x)]


def item(i, d, t, ph=()):
    low = t.lower()
    if len(t) < 12 or re.search(HARD, low) or re.search(SOLD, low) or re.search(ASK, low):
        return None
    sells = re.search(r"\bпрода(?:м|ю|[её]тся|ются)\b|распрода|в продаже|\bотда[мю]\b", low[:250])
    if not sells and re.search(NOSALE, low) or "нячанг" in low and "дананг" not in low:
        return None
    p, v = price(t)
    if not p and not re.search(r"прода[юёеё]|продам|отда[мю]|распродаж|в продаже", low):
        return None
    ls = clean(t)
    skip = r"(?i)^(всем )?(привет\w*|здравствуйте|добрый (день|вечер)|доброе утро|хай|ребята|друзья)?[\s,.!]*(дананг|и с наступающим\w*|с наступающим.*)?[\s,.!)]*(также |к )?(продам|продаю|продаж[аеу]|прода[её]тся|распродажа|распродаю|отдам|срочно|в связи с (переездом|отъездом)|цен[аы] снижен[аы]|сниженная цена)?( (личные |свои |разные )?вещи)?\W*$|^[\d\s.,]+(млн|миллион\w*|тыс\w*|[кkт]|vnd|d|₫)?\W*(vnd)?$"
    ls = [x for x in ls if not re.match(skip, x)]
    if not ls:
        return None
    title = re.sub(r"(?i)^((всем )?(привет\w*|здравствуйте|добрый день|добрый вечер)[\s,.!]*)?(срочно[\s,.!]*)?(продам|продаю|прода[её]тся|отдам|отдаю)\s+", "", ls[0]).strip()
    title = re.sub(r"^\d{1,2}\s*[.)]\s*|^\d\s+(?=[A-ZА-Я])", "", title)
    title = title[:1].upper() + title[1:]
    rest = " ".join(ls[1:])
    cut = lambda s, n: s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(" ,.;:-") + "…"
    if len(title) > 80 and not rest:
        rest = title
    find = lambda z: [(m.start(), k) for k, rx in KINDS for m in [re.search(rx, z.lower())] if m]
    hit = find(title) or find(" ".join(ls)[:400])
    if not hit and re.search(r"размер|\b(?:xs|xl|[sml]-[sml])\b", low):
        hit = [(0, "wear")]
    return dict(id=i, k=min(hit)[1] if hit else "misc", t=cut(title, 80), n=cut(rest, 170), p=p, v=v, f=list(ph), d=(d + dt.timedelta(hours=7)).date().isoformat())


def main():
    try:
        old = json.load(open(OUT))
    except (OSError, ValueError):
        old = {"last": 0, "items": []}
    if old.get("ver") != VER:
        old = {"items": []}
    last = old.get("last") or 0
    top = last_id(last or START)
    got = {}
    if last:
        got = many(list(range(last + 1, top + 1)))
    else:
        i = top
        while i > max(0, top - MAX):
            part = many(list(range(i - 99, i + 1))); got.update(part)
            ds = [v[0] for v in part.values() if v]
            if ds and max(ds) < OLD:
                break
            i -= 100
    again = many([x["id"] for x in old["items"]])
    keep = {x["id"]: x for x in old["items"] if again[x["id"]] is False}   # не загрузилось: оставляем как было
    got.update({i: v for i, v in again.items() if v is not False})
    bad = sum(v is False for v in got.values())
    if got and bad > len(got) / 3:
        sys.exit("::error::Telegram не отвечает, старые объявления оставлены.")
    items, seen, no = list(keep.values()), set(), []
    for i in sorted(got, reverse=True):
        v = got[i]
        if not v or v[0] < OLD:
            continue
        x = item(i, *v)
        key = re.sub(r"\W+", "", v[1].lower())[:120]
        if x and key not in seen:
            seen.add(key); items.append(x)
        elif not x and v[1]:
            no.append(" ".join(clean(v[1]))[:90])
    items = [x for x in items if x["d"] >= (OLD + dt.timedelta(hours=7)).date().isoformat()]
    items.sort(key=lambda x: -x["id"])
    real = [i for i, v in got.items() if v]
    if not items:
        sys.exit("::error::Объявлений не нашлось, файл не меняю.")
    json.dump({"updated": (NOW + dt.timedelta(hours=7)).isoformat()[:16], "ver": VER, "last": max(real + [last]), "items": items},
              open(OUT, "w"), ensure_ascii=False, indent=0)
    hosts = {}
    for x in items:
        for u in x.get("f", []):
            hosts[u.split("/")[2]] = hosts.get(u.split("/")[2], 0) + 1
    print("с фото", sum(bool(x.get("f")) for x in items), hosts, next((x["f"][0] for x in items if x.get("f")), ""))
    print("последнее", max(real + [last]), "проверено", len(got), "ошибок", bad, "объявлений", len(items))
    if os.environ.get("SHOW"):
        print("НЕ ВОШЛИ:"); print("\n".join(no[:150]))


if __name__ == "__main__":
    main()
