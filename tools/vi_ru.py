"""Перевод названий объявлений с вьетнамского по словарю: предмет + марка и модель + свойства через запятую.
Чего словарь не знает, выбрасывается, поэтому перевод короткий, но без выдумок. Точные переводы лежат в ru.json."""
import re

# предметы: первое найденное в названии становится началом перевода
NOUN = """máy giặt sấy=Стирально-сушильная машина|máy giặt=Стиральная машина|máy sấy tóc=Фен|máy sấy quần áo=Сушильная машина|máy sấy=Сушильная машина|máy rửa chén=Посудомоечная машина|máy rửa bát=Посудомоечная машина
tủ đông mát=Холодильник с морозильной камерой|tủ lạnh mini=Мини-холодильник|tủ lạnh=Холодильник|tủ mát=Холодильная витрина|tủ đông=Морозильник|tủ quần áo=Шкаф для одежды|tủ giày=Обувница|tủ bếp=Кухонный шкаф|tủ điện=Электрощит|tủ sách=Книжный шкаф|tủ đầu giường=Прикроватная тумба|tủ kính=Стеклянная витрина|tủ nhựa=Пластиковый шкаф|tủ=Шкаф
máy lạnh=Кондиционер|điều hòa=Кондиционер|máy nước nóng=Водонагреватель|bình nóng lạnh=Водонагреватель|máy lọc không khí=Очиститель воздуха|máy hút ẩm=Осушитель воздуха|máy lọc nước=Фильтр для воды|cây nước nóng lạnh=Кулер для воды|máy phát điện=Генератор
máy hút bụi=Пылесос|robot hút bụi=Робот-пылесос|máy hút sữa=Молокоотсос|bình hứng sữa=Ёмкость для сцеживания молока|máy hâm sữa=Подогреватель бутылочек|máy tiệt trùng=Стерилизатор|bình sữa=Детская бутылочка
nồi chiên không dầu=Аэрогриль|nồi cơm điện=Рисоварка|nồi cơm=Рисоварка|nồi áp suất=Скороварка|nồi=Кастрюля|chảo=Сковорода|lò vi sóng=Микроволновка|lò nướng=Духовка|bếp từ=Индукционная плита|bếp gas=Газовая плита|bếp hồng ngoại=Инфракрасная плита|bếp nướng=Гриль|bếp=Плита|ấm siêu tốc=Чайник|bình đun=Чайник|máy pha cà phê=Кофемашина|máy xay sinh tố=Блендер|máy xay=Измельчитель|máy ép=Соковыжималка|máy nướng bánh=Тостер|bàn ủi=Утюг|bàn là=Утюг|quạt điều hòa=Охладитель воздуха|quạt đứng=Напольный вентилятор|quạt trần=Потолочный вентилятор|quạt=Вентилятор
bóng đèn xe máy=Лампа для мотобайка|đèn pin=Фонарик|đèn bàn=Настольная лампа|đèn trần=Потолочный светильник|bóng đèn=Лампочка|đèn=Светильник|bình hoa giả=Искусственные цветы в вазе|bình hoa=Ваза|lọ hoa=Ваза|hộp đựng bánh kẹo=Коробка для сладостей|hộp=Коробка|cân đồng hồ=Весы со стрелкой|cân trẻ em=Детские весы|cân=Весы|lư đồng=Бронзовая курильница|tượng=Статуэтка|tranh=Картина|gương=Зеркало|thảm=Ковёр|rèm=Шторы|cây cảnh=Комнатное растение
quầy lễ tân=Стойка администратора|quầy=Стойка|cửa kính=Стеклянная дверь|cửa xếp=Складная дверь|cửa=Дверь|sàn nhựa=Пластиковый настил|khung bảo vệ=Защитная решётка|két sắt=Сейф|thang=Лестница
bàn ghế=Стол со стульями|bàn học=Письменный стол|bàn làm việc=Рабочий стол|bàn trang điểm=Туалетный столик|bàn ăn=Обеденный стол|bàn trà=Журнальный столик|bàn=Стол|ghế văn phòng=Офисное кресло|ghế gaming=Игровое кресло|ghế massage=Массажное кресло|ghế tập tạ=Скамья для тренировок|ghế ăn dặm=Детский стульчик для кормления|ghế ăn=Детский стульчик для кормления|ghế ô tô=Автокресло|ghế sofa=Диван|ghế=Стул|sofa=Диван|giường=Кровать|nệm=Матрас|gối=Подушка|chăn=Одеяло|kệ sách=Книжная полка|kệ=Полка
xe đạp điện=Электровелосипед|xe máy điện=Электробайк|xe điện=Электробайк|xe đạp trẻ em=Детский велосипед|giày thể thao=Кроссовки|màn hình apple iphone=Экран для iPhone|máy tính bàn=Компьютер|xe đạp đua=Гоночный велосипед|xe đạp gấp=Складной велосипед|xe đạp địa hình=Горный велосипед|xe đạp đường phố=Городской велосипед|xe đạp thể thao=Спортивный велосипед|xe đạp=Велосипед|xe tay ga=Скутер|xe côn tay=Мотоцикл|xe đẩy=Детская коляска|xe lắc=Детская машинка-каталка|xe trượt=Самокат|xe chòi chân=Беговел
động cơ xe điện=Двигатель для электробайка|động cơ=Двигатель|mâm xe=Диски|mâm=Диски|vô lăng=Руль|vành=Обод|lốp=Шина|vỏ xe=Шина|bình ắc quy=Аккумулятор|ắc quy=Аккумулятор|bình acquy=Аккумулятор|pô xe máy=Глушитель|pô=Глушитель|má phanh đĩa=Тормозные колодки|má phanh=Тормозные колодки|họng ga=Дроссельная заслонка|phuộc sau=Задние амортизаторы|phuộc trước=Передняя вилка|phuộc=Амортизаторы|baga=Багажник|thùng=Кофр|che két nước=Защита радиатора|yên xe=Сиденье|kính chiếu hậu=Зеркала|gương chiếu hậu=Зеркала|bọc ghế=Чехлы на сиденья|bộ bọc=Чехлы|camera hành trình=Видеорегистратор|mũ bảo hiểm=Шлем|nón bảo hiểm=Шлем|áo mưa=Дождевик
màn hình=Монитор|điện thoại=Телефон|máy tính bảng=Планшет|máy tính=Компьютер|laptop=Ноутбук|tai nghe=Наушники|loa=Колонка|dàn âm thanh=Аудиосистема|amply=Усилитель|micro=Микрофон|tivi=Телевизор|máy chiếu=Проектор|máy ảnh=Фотоаппарат|ống kính=Объектив|máy quay=Видеокамера|camera=Камера|bàn phím=Клавиатура|chuột=Мышь|máy in=Принтер|ốp lưng=Чехол|củ sạc=Зарядка|sạc dự phòng=Внешний аккумулятор|sạc=Зарядка|dây cáp=Кабель|đồng hồ định vị trẻ em=Детские часы с GPS|đồng hồ thông minh=Умные часы|đồng hồ=Часы|ổ cứng=Жёсткий диск|card màn hình=Видеокарта|vga=Видеокарта|main=Материнская плата|nguồn=Блок питания|máy chơi game=Игровая приставка|tay cầm=Геймпад|đầu thu=Приставка
nôi điện=Электрическая люлька|nôi=Люлька|cũi=Детская кроватка|địu=Слинг-переноска|bodysuit=Боди|đồ chơi=Игрушка|xếp hình=Конструктор|tã=Подгузники|bỉm=Подгузники|quần áo=Одежда|áo khoác=Куртка|áo thun=Футболка|áo sơ mi=Рубашка|áo=Кофта|quần=Штаны|váy=Платье|đầm=Платье|giày=Обувь|dép=Шлёпанцы|túi xách=Сумка|túi=Сумка|balo=Рюкзак|vali=Чемодан|nón=Кепка|mũ=Кепка|kính mát=Солнечные очки|kính=Очки|nước hoa=Духи|nhẫn=Кольцо|dây chuyền=Цепочка|vòng tay=Браслет
vợt pickleball=Ракетка для пиклбола|vợt cầu lông=Ракетка для бадминтона|vợt tennis=Теннисная ракетка|vợt bóng bàn=Ракетка для настольного тенниса|vợt=Ракетка|máy chạy bộ=Беговая дорожка|dàn tạ đa năng=Силовой тренажёр|dàn tạ=Силовой тренажёр|tạ=Гантели|máy tập=Тренажёр|xe đạp tập=Велотренажёр|gậy golf=Клюшки для гольфа|lều=Палатка|cần câu=Удочка|ván lướt=Доска для сёрфинга|trống cajon=Кахон|trống=Барабан|piano cơ=Акустическое пианино|piano điện=Цифровое пианино|piano=Пианино|đàn organ=Синтезатор|đàn guitar=Гитара|guitar=Гитара|ukulele=Укулеле|đàn=Музыкальный инструмент|sách=Книга|truyện=Книги|ngôi sao giấy=Бумажные звёздочки|mô hình=Фигурка|máy khoan=Дрель|máy hàn=Сварочный аппарат|máy bơm=Насос|máy may=Швейная машина|hồ cá=Аквариум|chuồng=Клетка|lồng=Клетка"""
# свойства: уходят в конец через запятую
PROP = """xanh dương đậm=тёмно-синий|xanh dương=синий|xanh lá=зелёный|xanh rêu=болотный|xanh mint=мятный|xanh ngọc=бирюзовый|xanh đậm=тёмно-синий|xanh đen=сине-чёрный|xanh xám=серо-голубой|xanh than=тёмно-синий|xanh lam=голубой|đen bóng=чёрный глянец|đen nhám=чёрный матовый|đỏ đô=бордовый|nâu đỏ=красно-коричневый|titan tự nhiên=натуральный титан|gỗ tự nhiên=натуральное дерево|nhiều màu sắc=разноцветный
đỏ=красный|đen=чёрный|trắng=белый|bạc=серебристый|xám=серый|ghi=серый|nâu=коричневый|vàng=жёлтый|hồng=розовый|tím=фиолетовый|cam=оранжевый|be=бежевый|kem=кремовый|xanh=синий или зелёный
đã qua sử dụng=|đã sử dụng=|chính chủ=от владельца|nguyên zin=всё родное|nguyên rin=всё родное|zin=родная деталь|rất ít dùng=почти без использования|ít dùng=мало пользовались|ít sử dụng=мало пользовались|mới dùng 3 lần=использовали 3 раза|còn mới keng=как новый|còn mới=как новый|như mới=как новый|like new=как новый|máy êm=мотор работает тихо|thay màn pin=заменены экран и батарея|nứt màn=трещина на экране|hỏng=не работает|hư=не работает|bán xác=на запчасти|xác=на запчасти|bể màn=разбит экран|new seal=в заводской упаковке|nguyên seal=в заводской упаковке|quốc tế=международная версия|fullbox=полный комплект|đồ xưa=винтаж|cổ=винтаж
cửa ngang=фронтальная загрузка|cửa trước=фронтальная загрузка|cửa trên=вертикальная загрузка|công nghiệp=для бизнеса|gấp gọn=складная конструкция|inox=нержавейка|thép không gỉ=нержавеющая сталь|hợp kim=сплав|khung nhôm=алюминиевая рама|khung thép=стальная рама|khung carbon=карбоновая рама|nhôm=алюминий|thép=сталь|sắt=железо|cường lực=закалённое стекло|gỗ=дерево|gốm=керамика|nhựa=пластик|da nappa=кожа наппа|da=кожа|vải lưới=сетчатая ткань|silicone=силикон|kim loại=металл|chịu lực=повышенной прочности|unisex=унисекс|nam=для мужчин|nữ=для женщин|trẻ em=для детей|cho bé=для детей|em bé=для детей|nhật bản=Япония|nhật=Япония|thái lan=Таиланд|thái=тайская сборка|hàn quốc=Корея|đức=Германия|bánh béo=толстые колёса"""
DROP = r"bán hoặc đổi.*|\b(?:ngon|keng|xe|và|đui|sọc|đồ|trang|vân|lông|bộ|chiếc|combo|còn|khác|ô tô|từ|cho|mềm|dùng)\b|thanh lý|cần bán|bán rẻ|bán gấp|cần pass|\bpass\b|\bbán\b|giá rẻ|giá tốt|sale năm mới|sale lộc đầu năm|xả hàng|\bmàu\b|\bchiếc\b|\bcũ\b|\bmới\b|\bxe máy\b|điện thoại thông minh|hoặc đổi.*|\btặng\b.*|năm mới"
COLORS = set("тёмно-синий синий зелёный болотный мятный бирюзовый сине-чёрный серо-голубой голубой бордовый красно-коричневый разноцветный красный чёрный белый серебристый серый коричневый жёлтый розовый фиолетовый оранжевый бежевый кремовый".split()) | {"чёрный глянец", "чёрный матовый", "синий или зелёный", "натуральный титан"}
WORDS = [(r"\bsize\s*", "размер "), (r"(?<![-\w])(\d+)\s*(?:lít|lit|l)\b", r"\1 л"), (r"(\d(?:[.,]\d)?)\s*kg\b", r"\1 кг"), (r"(\d)\s*cánh\b", r"\1 двери"), (r"(\d+)\s*lõi\b", r"\1 ступеней"), (r"(\d(?:[.,]\d)?)\s*hp\b", r"\1 л.с."),
         (r"(\d)\s*inch(?:es)?\b", r"\1″"), (r"(\d)\s*w\b", r"\1 Вт"), (r"(\d)\s*kw\b", r"\1 кВт"), (r"(\d)\s*v\b", r"\1 В"), (r"(\d)\s*ah\b", r"\1 А·ч"), (r"(\d)\s*km\b", r"\1 км")]
KEEP = {"Hòa Phát": "Hoa Phat", "Nhơn Hòa": "Nhon Hoa", "Biên Hòa": "Бьенхоа", "Điện Quang": "Dien Quang", "Rạng Đông": "Rang Dong", "Việt Nhật": "Viet Nhat", "Liên Á": "Lien A", "Thống Nhất": "Thong Nhat", "Đại Việt": "Dai Viet"}
VI = re.compile(r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]", re.I)
table = lambda s: sorted((p.split("=") for p in s.replace("\n", "|").split("|")), key=lambda p: -len(p[0]))
NOUN, PROP = table(NOUN), table(PROP)
W = lambda k: r"(?<![\w])" + re.escape(k) + r"(?![\w])"
PHONE = {"Телефон", "Мотобайк", "Ноутбук"}


def ru(title, kind=""):
    """(перевод, всё ли понял словарь)"""
    s = title
    for k, v in KEEP.items():
        s = re.sub(re.escape(k), v, s, flags=re.I)
    s = re.split(r"\s/\s", s)[0]
    hits = [(m.start(), -len(k), k, v) for k, v in NOUN for m in [re.search(W(k), s, re.I)] if m]
    noun = ""
    if hits:
        _, _, k, noun = min(hits)
        s = re.sub(W(k), " ", s, count=1, flags=re.I)
    s = re.sub(DROP, " ", s, flags=re.I)
    props = []
    for k, v in PROP:
        m = re.search(W(k), s, re.I)
        if m:
            s = s[:m.start()] + " " + s[m.end():]
            if v and v not in props:
                props.append((m.start(), v))
    for a, b in WORDS:
        s = re.sub(a, b, s, flags=re.I)
    words = s.split()
    left = [w for w in words if VI.search(w)]
    s = " ".join(w for w in words if not VI.search(w))
    s = re.sub(r"\s+", " ", re.sub(r"(^|\s)[-–,.|/]+(?=\s|$)", " ", s)).strip(" -–,.|/")
    if s.isupper() and len(s) > 5:            # КРИЧАЩИЕ названия
        s = " ".join(w if re.search(r"\d", w) or len(w) < 4 else w.capitalize() for w in s.split())
    if not noun and kind and kind not in PHONE:
        noun = kind
    if noun in ("Телефон", "Ноутбук") and re.match(r"(?i)apple|iphone|macbook|samsung|oppo|vivo|xiaomi", s):
        noun = ""
    props = list(dict.fromkeys(v for _, v in sorted(props)))
    col = [v for v in props if v in COLORS]
    props = [v for v in props if v not in COLORS]
    if col:
        props.append("цвет " + " и ".join(col[:2]))
    out = (" ".join(x for x in (noun, s) if x) + (", " + ", ".join(props) if props else "")).strip(" ,")
    return (out[:1].upper() + out[1:])[:110] or kind, not left
