"""Объявления участников из группы @vyhodi_danang: берём только сообщения с меткой #продам.
Имена и контакты не сохраняются, в приложении стоит ссылка на сообщение."""
import datetime as dt, json, re, sys
import market as m

m.GROUP = "vyhodi_danang"
OUT, DAYS = "ours.json", 30
OLD = m.NOW - dt.timedelta(days=DAYS)
TAG = r"(?i)#(?:продам|продаю|отдам)\b"
CAT = {"байки": "bike", "техника": "tech", "дом и мебель": "home", "одежда": "wear", "детское": "kids", "спорт и отдых": "sport", "разное": "misc"}
BAN = m.HARD + r"|казино|ставк\w+ на|заработ|наркот|мефедрон|гашиш|паспорт|секс|интим"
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


def main():
    try:
        old = json.load(open(OUT))
    except (OSError, ValueError):
        old = {"last": 0, "items": []}
    last, got, i = old["last"], {}, max(1, old["last"] - 120)     # последние 120 перечитываем: их могли исправить или удалить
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
    live = [i for i, v in got.items() if v]
    json.dump({"updated": (m.NOW + dt.timedelta(hours=7)).isoformat()[:16], "last": max(live + [last]), "items": items}, open(OUT, "w"), ensure_ascii=False, indent=0)
    print("сообщений видно", len(live), "последнее", max(live + [last]), "объявлений", len(items), "с фото", sum(bool(x["f"]) for x in items))


if __name__ == "__main__":
    main()
