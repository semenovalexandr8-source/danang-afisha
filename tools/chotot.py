"""Свежие б/у объявления Дананга с открытых страниц категорий Chợ Tốt -> chotot.json.
Только первая страница каждой категории (остальное закрыто в robots.txt), без имён и телефонов. Фото не копируются: показываются с сервера Chợ Tốt, ссылка ведёт туда же."""
import datetime as dt, json, re, sys, time, urllib.error, urllib.request
import urllib.robotparser

UA = "AfishaDanangBot/1.0 (+https://semenovalexandr8-source.github.io/danang-afisha/)"
OUT, DAYS = "chotot.json", 4
W, X = "https://www.chotot.com/mua-ban-", "https://xe.chotot.com/mua-ban-"
PAGES = [
    (X + "xe-may-da-nang", "bike", "Мотобайк"), (X + "phu-tung-xe-da-nang", "bike", "Запчасти"),
    (X + "xe-dap-da-nang", "sport", "Велосипед"), (W + "dien-thoai-da-nang", "tech", "Телефон"),
    (W + "laptop-da-nang", "tech", "Ноутбук"), (W + "do-dien-tu-da-nang", "tech", "Электроника"),
    (W + "tu-lanh-may-lanh-may-giat-da-nang", "home", "Бытовая техника"),
    (W + "do-gia-dung-noi-that-cay-canh-da-nang", "home", "Мебель и дом"),
    (W + "noi-that-do-gia-dung-khac-da-nang", "home", "Для дома"), (W + "do-dung-me-va-be-da-nang", "kids", "Детское"),
    (W + "thoi-trang-do-dung-ca-nhan-da-nang", "wear", "Одежда и личные вещи"),
    (W + "giai-tri-the-thao-so-thich-da-nang", "sport", "Спорт и хобби"),
]
NAMES = {5010: "Телефон", 5020: "Телевизор или звук", 5030: "Ноутбук", 5040: "Планшет", 5050: "Фото и видео", 5060: "Аксессуары",
         5070: "Компьютер", 5080: "Комплектующие", 5090: "Часы или браслет", 2020: "Мотобайк", 2030: "Запчасти", 2060: "Велосипед"}
RU = [(r"\bcân\b", "Весы"), (r"máy sấy tóc", "Фен"), (r"ghế tập", "Тренажёр"), (r"địu", "Слинг или переноска"), (r"gậy golf", "Клюшки для гольфа"), (r"xe đạp điện", "Электровелосипед"), (r"xe điện|xe máy điện", "Электробайк"), (r"mũ bảo hiểm|nón bảo hiểm|nón fullface", "Шлем"), (r"vợt pickleball", "Ракетка для пиклбола"),
      (r"vợt cầu lông", "Ракетка для бадминтона"), (r"vợt tennis", "Теннисная ракетка"), (r"xbox|playstation|\bps ?[345]\b|nintendo|máy chơi game", "Игровая приставка"),
      (r"tủ lạnh|tủ mát", "Холодильник"), (r"tủ đông", "Морозильник"), (r"máy giặt", "Стиральная машина"), (r"máy sấy", "Сушильная машина"), (r"máy lạnh|điều hòa", "Кондиционер"), (r"máy hút sữa", "Молокоотсос"),
      (r"máy hút bụi", "Пылесос"), (r"máy lọc nước", "Фильтр для воды"), (r"lọc không khí", "Очиститель воздуха"), (r"hút ẩm", "Осушитель воздуха"), (r"máy phát điện", "Генератор"), (r"ấm siêu tốc", "Чайник"),
      (r"nồi chiên", "Аэрогриль"), (r"nồi cơm", "Рисоварка"), (r"lò vi sóng", "Микроволновка"), (r"máy pha cà phê", "Кофемашина"), (r"bếp", "Плита"), (r"quạt", "Вентилятор"), (r"tivi|\btv\b", "Телевизор"),
      (r"tai nghe", "Наушники"), (r"\bloa\b", "Колонка"), (r"màn hình", "Монитор"), (r"máy ảnh|canon|nikon|fujifilm", "Фотоаппарат"), (r"ipad|máy tính bảng|galaxy tab", "Планшет"), (r"đồng hồ|watch", "Часы"), (r"macbook|laptop", "Ноутбук"),
      (r"xe đẩy", "Детская коляска"), (r"cũi|nôi", "Детская кроватка"), (r"ghế ăn", "Детский стульчик"), (r"ghế ô tô", "Автокресло"), (r"sofa", "Диван"), (r"giường", "Кровать"), (r"nệm", "Матрас"), (r"\btủ\b", "Шкаф"), (r"bàn ghế", "Стол и стулья"), (r"\bghế", "Стул или кресло"),
      (r"\bbàn\b", "Стол"), (r"\bkệ\b", "Полка"), (r"\bgương", "Зеркало"), (r"\bđèn", "Лампа"), (r"đàn|guitar|piano|organ", "Музыкальный инструмент"), (r"giày", "Обувь"), (r"dép", "Шлёпанцы"), (r"túi|balo", "Сумка или рюкзак"), (r"váy|đầm", "Платье"), (r"\báo\b", "Одежда"),
      (r"xe đạp", "Велосипед"), (r"vali", "Чемодан"), (r"tạ\b|máy chạy bộ|máy tập", "Тренажёр"), (r"lều", "Палатка"), (r"sách|truyện", "Книги")]
GAME = r"xbox|playstation|\bps ?[345]\b|nintendo|máy chơi game"
TZ = dt.timezone(dt.timedelta(hours=7))
NOW = dt.datetime.now(TZ)


def page(u):
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "vi"}), timeout=30) as r:
                s = r.read().decode("utf-8", "replace")
            m = re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', s, re.S)
            return json.loads(m.group(1))["props"]["initialState"]["adlisting"]["data"]["ads"]
        except (urllib.error.URLError, TimeoutError, ConnectionError, AttributeError, KeyError, ValueError, TypeError) as e:
            err = e; time.sleep(4 * (n + 1))
    print("::warning::не открылось", u, err)
    return None


def main():
    try:
        old = json.load(open(OUT))["items"]
    except (OSError, ValueError, KeyError):
        old = []
    bots = {}
    for h in ("https://www.chotot.com", "https://xe.chotot.com"):   # правила сайта проверяем каждый раз
        rp = urllib.robotparser.RobotFileParser()
        try:
            with urllib.request.urlopen(urllib.request.Request(h + "/robots.txt", headers={"User-Agent": UA}), timeout=30) as r:
                rp.parse(r.read().decode().splitlines())
            bots[h] = rp
        except urllib.error.URLError as e:
            print("::warning::robots.txt", h, e)
    got, ok = {}, 0
    for u, k, name in PAGES:
        h = u.split("/mua-ban")[0]
        if h not in bots or not bots[h].can_fetch("AfishaDanangBot", u):
            print("::warning::закрыто правилами сайта", u); continue
        ads = page(u); time.sleep(2)
        if ads is None:
            continue
        ok += 1; n = 0
        for a in ads:
            t = re.sub(r"[\U0001F000-\U0001FFFF\u2190-\u2BFF\uFE0F\u200b-\u200d]", " ", a.get("subject") or "")
            t = re.sub(r"\s+", " ", re.sub(r"(?<!\d)0\d{2}[\s.]?\d{3}[\s.]?\d{3,4}(?!\d)", " ", t)).strip(" -–.,!*|")
            price, ms, lid = a.get("price") or 0, a.get("list_time") or 0, a.get("list_id")
            cond = a.get("condition_ad") or a.get("elt_condition")
            if not lid or len(t) < 3 or a.get("type", "s") != "s" or a.get("region_v2", 3017) != 3017:
                continue
            new = a.get("condition_ad") == 2 or cond == 2 and "condition_ad" in a
            if new or re.search(r"(?i)thu mua|cần mua|mua lại|trả góp|nợ xấu", t):
                continue
            d = dt.datetime.fromtimestamp(ms / 1000, TZ) if ms else NOW
            if d < NOW - dt.timedelta(days=DAYS * 7):
                continue
            p = ("даром" if a.get("giveaway") else "") if price < 10000 else (f"{price/1e6:.4g} млн ₫" if price >= 1e6 else f"{price/1e3:.4g} тыс. ₫").replace(".", ",", 1).replace(" тыс, ", " тыс. ")
            area = re.sub(r"^(Quận|Q\.|Huyện|Thành phố)\s*", "", a.get("area_name") or "")
            name2 = NAMES.get(a.get("category"), name)
            if name2 not in ("Мотобайк", "Телефон", "Ноутбук", "Запчасти") or re.search(r"(?i)xe (máy )?điện", t) and name2 == "Мотобайк":
                name2 = next((r for rx, r in RU if re.search(rx, t.lower())), name2)
            got[lid] = dict(id=f"c{lid}", k="tech" if re.search(GAME, t.lower()) else k, t=t[:1].upper() + t[1:90], n=name2 + (f", {area}" if area else ""),
                            p=p, v=price if price >= 10000 else 0 if p else None, d=d.date().isoformat(), ts=int(ms / 1000),
                            f=[i for i in dict.fromkeys(max([z.get("image") or "" for z in a.get("image_thumbnails") or []], [z if isinstance(z, str) else "" for z in a.get("images") or []], key=len)) if i.startswith("https://cdn.chotot.com/")][:10] or [i for i in [a.get("image")] if i],
                            u=f"{h}/{lid}.htm", seen=NOW.date().isoformat()); n += 1
        print(k, name, len(ads), "взято", n)
    if not ok:
        sys.exit("::error::Chợ Tốt не ответил, старые объявления оставлены.")
    lim = (NOW - dt.timedelta(days=DAYS)).date().isoformat()
    for x in old:
        got.setdefault(int(x["id"][1:]), x) if x["seen"] >= lim else None
    items = sorted(got.values(), key=lambda x: -x["ts"])
    json.dump({"updated": NOW.isoformat()[:16], "items": items}, open(OUT, "w"), ensure_ascii=False, indent=0)
    print("всего", len(items), "с фото", sum(bool(x.get("f")) for x in items)); [print(x["k"], x["n"], "|", x["t"], "|", x["p"], "|", x["d"], x["u"]) for x in items[::4]]


if __name__ == "__main__":
    main()
