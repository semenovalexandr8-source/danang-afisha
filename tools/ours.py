"""Объявления участников из группы @vyhodi_danang: берём только сообщения с меткой #продам.
Имена и контакты не сохраняются, в приложении стоит ссылка на сообщение.
Выезды: сообщение организатора с меткой #выезд. Кто едет: сообщения #еду (ответом на выезд или с его датой), сохраняется только число."""
import datetime as dt, hashlib, html, json, re, sys
import market as m

m.GROUP = "vyhodi_danang"
OUT, DAYS = "ours.json", 30
OLD = m.NOW - dt.timedelta(days=DAYS)
TAG = r"(?i)#(?:продам|продаю|отдам)\b"
CAT = {"байки": "bike", "техника": "tech", "дом и мебель": "home", "одежда": "wear", "детское": "kids", "спорт и отдых": "sport", "разное": "misc"}
BAN = m.HARD + r"|казино|ставк\w+ на|заработ|наркот|мефедрон|гашиш|паспорт|секс|интим"
ORG = {"fd0c6cb16a17238b"}                   # чьи выезды показываем: sha256 от имени пользователя в Telegram, первые 16 знаков
GO = {x["t"].lower(): x["id"] for x in json.load(open("go.json"))["places"]}
MON = ["январ", "феврал", "март", "апрел", "ма[йя]", "июн", "июл", "август", "сентябр", "октябр", "ноябр", "декабр"]
today = lambda: (m.NOW + dt.timedelta(hours=7)).date()
field = lambda t, k: (re.search(rf"(?im)^\s*{k}\s*:\s*(.+)$", t) or [0, ""])[1].strip()


def ad(i, d, t, ph):
    low = t.lower()
    if not re.search(TAG, t) or re.search(m.SOLD, low) or re.search(BAN, low):
        return None
    body = re.sub(r"(?im)^\s*(?:цена|категория|район)\s*:.*$", "", re.sub(TAG, " ", t))
    ls = m.clean(body)
    if not ls:
        return None
    cost = field(t, "цена")
    p, v = m.price("цена: " + cost) if cost else m.price(t)
    if not p and re.search(r"(?i)#отдам|даром|бесплатно", t):
        p, v = "даром", 0
    k = CAT.get(field(t, "категория").lower())
    if not k:
        hit = [(x.start(), n) for n, rx in m.KINDS for x in [re.search(rx, " ".join(ls).lower())] if x]
        k = min(hit)[1] if hit else "misc"
    cut = lambda s, n: s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(" ,.;:-") + "…"
    title, rest, r = ls[0][:1].upper() + ls[0][1:], " ".join(ls[1:]), field(t, "район")
    if len(title) > 80 and not rest:
        rest = title
    note = ". ".join(x for x in (rest.rstrip("."), ("Район: " + " ".join(m.clean(r))) if r else "") if x)
    return dict(id=f"v{i}", u=f"https://t.me/{m.GROUP}/{i}", k=k, t=cut(title, 80), n=cut(note, 300), p=p, v=v, f=ph,
                d=(d + dt.timedelta(hours=7)).date().isoformat())


def who(i):
    """(автор, на какое сообщение ответ)"""
    s = m.KEEP.get(i) or ""
    a = re.search(r'tgme_widget_message_author_name"[^>]*href="https://t\.me/([^"/?]+)"', s) or re.search(r'href="https://t\.me/([^"/?]+)"[^>]*class="tgme_widget_message_author_name"', s)
    n = re.search(r'tgme_widget_message_author_name"[^>]*>(.*?)</', s, re.S)
    rp = re.search(r'class="tgme_widget_message_reply[^"]*"[^>]*href="https://t\.me/[^"/]+/(\d+)', s) or re.search(r'href="https://t\.me/[^"/]+/(\d+)[^"]*"[^>]*class="tgme_widget_message_reply', s)
    name = re.sub(r"<[^>]+>", "", n.group(1)).strip() if n else ""
    return (a.group(1).lower() if a else "имя:" + name if name else f"#{i}"), (int(rp.group(1)) if rp else 0)


def day(t):
    """дата из текста: 06.01.2027, 6.01, 6 января"""
    for g in [re.search(r"\b(\d{1,2})\.(\d{1,2})(?:\.(\d{4}|\d{2}))?\b", t), *[re.search(rf"(?i)\b(\d{{1,2}})\s+{x}\w*(?:\s+(\d{{4}}))?", t) for x in MON]]:
        if g:
            break
    else:
        return None
    if g.re.pattern.startswith("(?i)"):
        d, mo, y = int(g.group(1)), next(n for n, x in enumerate(MON, 1) if x in g.re.pattern), g.group(2)
    else:
        d, mo, y = int(g.group(1)), int(g.group(2)), g.group(3)
    try:
        if y:
            return dt.date(int(y) + (2000 if len(y) == 2 else 0), mo, d)
        x = dt.date(today().year, mo, d)
        return x if (today() - x).days < 120 else dt.date(today().year + 1, mo, d)
    except ValueError:
        return None


def trip(i, t):
    if not re.search(r"(?i)#выезд\b", t) or re.search(r"(?i)#отмена|выезд отмен", t) or hashlib.sha256(who(i)[0].encode()).hexdigest()[:16] not in ORG:
        return None
    d = day(field(t, "дата") or t)
    if not d or d < today():
        return None
    ls = [x.strip() for x in t.split("\n") if x.strip()]
    name = re.sub(r"(?i)#выезд\b[\s:.,-]*", "", next(x for x in ls if re.search(r"(?i)#выезд", x))).strip() or next((x for x in ls if "#" not in x and not re.match(r"(?i)(дата|сбор|мест)\s*:", x)), "")
    low = name.lower()
    pl = GO.get(low) or next((v for k, v in GO.items() if low and (low in k or k in low)), "")
    sb = field(t, "сбор")
    h = re.match(r"(\d{1,2})[:.](\d{2})[\s,]*", sb)
    mx = re.search(r"\d+", field(t, "мест"))
    skip = {name.lower()}
    note = " ".join(x for x in ls if "#" not in x and x.lower() not in skip and not re.match(r"(?i)(дата|сбор|мест)\s*:", x))
    return dict(id=i, pl=pl, t=name[:90] or "Выезд", d=d.isoformat(), s=f"{int(h.group(1)):02}:{h.group(2)}" if h else None, w=(sb[h.end():] if h else sb)[:120],
                mx=int(mx.group()) if mx else None, n=note[:400], u=f"https://t.me/{m.GROUP}/{i}", c=0)


def riders(trips, got):
    """сколько человек едет; организатор тоже едет, последнее слово человека главнее"""
    st = {x["id"]: {who(x["id"])[0]: 1} for x in trips}
    for i in sorted(k for k, v in got.items() if v):
        t = got[i][1]
        yes, no = re.search(r"(?i)#(?:еду|поеду)\b", t), re.search(r"(?i)#(?:не_?еду|не_?поеду|передумал\w*)\b", t)
        if not yes and not no:
            continue
        a, rp = who(i)
        x = next((x for x in trips if x["id"] == rp), None)
        if not x:
            d = day(t); same = [x for x in trips if d and x["d"] == d.isoformat()]
            x = next((x for x in same if x["t"].lower() in t.lower()), same[0] if len(same) == 1 else trips[0] if len(trips) == 1 and not d else None)
        if x:
            st[x["id"]].pop(a, None) if no else st[x["id"]].__setitem__(a, 1)
    for x in trips:
        x["c"] = len(st[x["id"]])


def main():
    try:
        old = json.load(open(OUT))
    except (OSError, ValueError):
        old = {"last": 0, "items": []}
    m.KEEP = {}
    plan = [x for x in old.get("trips", []) if x["d"] >= today().isoformat()]
    last, got, i = old["last"], {}, max(1, min([old["last"] - 120] + [max(x["id"], old["last"] - 4000) for x in plan]))     # последние 120 перечитываем: их могли исправить или удалить
    miss = 0
    while i <= last or miss < 120:
        part = m.many(list(range(i, i + 30)))
        got.update(part); i += 30
        miss = 0 if any(part.values()) else miss + 30
    got.update(m.many([int(x["id"][1:]) for x in old["items"] if int(x["id"][1:]) not in got]))
    if sum(v is False for v in got.values()) > len(got) / 3:
        sys.exit("::error::Telegram не отвечает, старые объявления оставлены.")
    items, seen = [x for x in old["items"] if got.get(int(x["id"][1:])) is False], set()
    for i in sorted(got, reverse=True):
        v = got[i]
        x = ad(i, *v) if v and v[0] >= OLD else None
        key = re.sub(r"\W+", "", v[1].lower())[:120] if x else ""
        if x and key not in seen:
            seen.add(key); items.append(x)
    items.sort(key=lambda x: -int(x["id"][1:]))
    trips = [x for x in plan if got.get(x["id"]) is False] + [x for x in (trip(i, v[1]) for i, v in got.items() if v) if x]
    riders(trips, got)
    for x in trips:                       # страница не открылась: число не уменьшаем
        x["c"] = max([x["c"]] + [y["c"] for y in plan if y["id"] == x["id"] and any(v is False for v in got.values())])
    trips.sort(key=lambda x: (x["d"], x["s"] or ""))
    live = [i for i, v in got.items() if v]
    json.dump({"updated": (m.NOW + dt.timedelta(hours=7)).isoformat()[:16], "last": max(live + [last]), "items": items, "trips": trips}, open(OUT, "w"), ensure_ascii=False, indent=0)
    print("сообщений видно", len(live), "последнее", max(live + [last]), "объявлений", len(items), "с фото", sum(bool(x["f"]) for x in items), "выездов", [(x["t"], x["d"], x["c"]) for x in trips])


if __name__ == "__main__":
    main()
