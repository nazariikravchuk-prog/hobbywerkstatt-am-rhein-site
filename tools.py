# -*- coding: utf-8 -*-
# Werkzeug-, Extra- und Auftrags-Katalog der Hobbywerkstatt (Preise vom bisherigen Preisblatt, inkl. MwSt.)
# unit: use = pro Nutzung, h = pro Stunde, day = pro Tag, wheel = pro Rad, once = einmalig
L = ("de", "en", "uk", "ru", "pl")

CATS = {
    "pkg":   ("Werkzeugpakete", "Tool packages", "Пакети інструментів", "Пакеты инструментов", "Pakiety narzędzi"),
    "lift":  ("Heben & Motor", "Lifting & engine", "Підйом і двигун", "Подъём и двигатель", "Podnoszenie i silnik"),
    "brake": ("Fahrwerk & Bremsen", "Suspension & brakes", "Ходова і гальма", "Ходовая и тормоза", "Zawieszenie i hamulce"),
    "gen":   ("Werkzeug & Zubehör", "Tools & accessories", "Інструмент і приладдя", "Инструмент и принадлежности", "Narzędzia i akcesoria"),
    "spec":  ("Diagnose & Reifen", "Diagnostics & tyres", "Діагностика і шини", "Диагностика и шины", "Diagnostyka i opony"),
    "help":  ("Hilfe vom Mechaniker", "Help from a mechanic", "Допомога механіка", "Помощь механика", "Pomoc mechanika"),
    "disp":  ("Entsorgung", "Disposal", "Утилізація", "Утилизация", "Utylizacja"),
    "park":  ("Abstellen über Nacht", "Overnight parking", "Стоянка на ніч", "Стоянка на ночь", "Postój na noc"),
}

UNITS = {
    "use":   ("pro Nutzung", "per use", "за використання", "за использование", "za użycie"),
    "h":     ("pro Stunde", "per hour", "за годину", "за час", "za godzinę"),
    "day":   ("pro Tag", "per day", "за добу", "за сутки", "za dobę"),
    "wheel": ("pro Rad", "per wheel", "за колесо", "за колесо", "za koło"),
    "once":  ("einmalig", "one-off", "разово", "разово", "jednorazowo"),
}

# id, cat, price (float) or None, unit, names, short description (optional)
TOOLS = [
    # Pakete
    ("p_oel", "pkg", 12, "use", ("Paket Ölwechsel", "Oil change package", "Пакет «Заміна масла»", "Пакет «Замена масла»", "Pakiet wymiana oleju")),
    ("p_brems", "pkg", 20, "use", ("Paket Bremsen", "Brake package", "Пакет «Гальма»", "Пакет «Тормоза»", "Pakiet hamulce")),
    ("p_fahrw", "pkg", 12, "use", ("Paket Fahrwerk", "Suspension package", "Пакет «Ходова»", "Пакет «Ходовая»", "Pakiet zawieszenie")),
    ("p_fahrwp", "pkg", 25, "use", ("Paket Fahrwerk Premium", "Suspension package Premium", "Пакет «Ходова Преміум»", "Пакет «Ходовая Премиум»", "Pakiet zawieszenie Premium")),
    ("p_zr", "pkg", 15, "use", ("Paket Zahnriemen", "Timing belt package", "Пакет «Ремінь ГРМ»", "Пакет «Ремень ГРМ»", "Pakiet pasek rozrządu")),
    ("p_kupp", "pkg", 12, "use", ("Paket Kupplung & Getriebe", "Clutch & gearbox package", "Пакет «Зчеплення і КПП»", "Пакет «Сцепление и КПП»", "Pakiet sprzęgło i skrzynia")),
    ("p_motor", "pkg", 20, "use", ("Paket Motorausbau", "Engine removal package", "Пакет «Зняття двигуна»", "Пакет «Снятие двигателя»", "Pakiet demontaż silnika")),
    # Heben & Motor
    ("motorbr", "lift", 10, "use", ("Motorbrücke", "Engine support bar", "Траверса для двигуна", "Траверса для двигателя", "Belka podporowa silnika")),
    ("motorkran", "lift", 10, "use", ("Motorkran", "Engine crane", "Кран для двигуна", "Кран для двигателя", "Żuraw do silnika")),
    ("getrh", "lift", 5, "use", ("Getriebeheber", "Transmission jack", "Стійка для КПП", "Стойка для КПП", "Podnośnik do skrzyni biegów")),
    ("wagenh", "lift", 5, "use", ("Rangierwagenheber", "Trolley jack", "Підкатний домкрат", "Подкатной домкрат", "Podnośnik żabka")),
    # Fahrwerk & Bremsen
    ("federsp", "brake", 10, "use", ("Federspanner", "Spring compressor", "Стяжка пружин", "Стяжка пружин", "Ściągacz sprężyn")),
    ("federspp", "brake", 25, "use", ("Federspanner Premium", "Spring compressor Premium", "Стяжка пружин Преміум", "Стяжка пружин Премиум", "Ściągacz sprężyn Premium")),
    ("lagerab", "brake", 10, "use", ("Lagerabzieher", "Bearing puller", "Знімач підшипників", "Съёмник подшипников", "Ściągacz łożysk")),
    ("abzkl", "brake", 5, "use", ("Abzieher klein", "Small puller", "Знімач малий", "Съёмник малый", "Ściągacz mały")),
    ("entl", "brake", 10, "use", ("Bremsen-Entlüftungsgerät", "Brake bleeder", "Прилад для прокачки гальм", "Прибор для прокачки тормозов", "Urządzenie do odpowietrzania hamulców")),
    ("entlfl", "brake", 18.5, "use", ("Entlüftungsgerät inkl. bis 1 l Bremsflüssigkeit", "Brake bleeder incl. up to 1 l brake fluid", "Прокачка гальм з гальмівною рідиною до 1 л", "Прокачка тормозов с тормозной жидкостью до 1 л", "Odpowietrzanie z płynem hamulcowym do 1 l")),
    ("boerdel", "brake", 10, "use", ("Bördelgerät für Bremsleitungen", "Brake line flaring tool", "Розвальцьовувач гальмівних трубок", "Развальцовщик тормозных трубок", "Zaciskarka do przewodów hamulcowych")),
    ("kolben", "brake", 5, "use", ("Bremskolben-Rücksteller", "Brake piston rewind tool", "Інструмент для втискання поршнів", "Инструмент для утапливания поршней", "Cofacz tłoczków hamulcowych")),
    # Allgemein
    ("bohr", "gen", 5, "use", ("Bohrmaschine", "Drill", "Дриль", "Дрель", "Wiertarka")),
    ("flex", "gen", 5, "use", ("Flex mit Scheibe", "Angle grinder with disc", "Болгарка з диском", "Болгарка с диском", "Szlifierka kątowa z tarczą")),
    ("booster", "gen", 5, "use", ("Starthilfe-Booster", "Jump starter", "Пусковий бустер", "Пусковой бустер", "Booster rozruchowy")),
    ("lampe", "gen", 1, "use", ("Handlampe", "Hand lamp", "Переносна лампа", "Переносная лампа", "Lampa warsztatowa")),
    ("handsch", "gen", 1.5, "once", ("Arbeitshandschuhe", "Work gloves", "Робочі рукавиці", "Рабочие перчатки", "Rękawice robocze")),
    # Spezial
    ("diag", "spec", 15, "use", ("Diagnose-Tablet zum Selbstauslesen", "Diagnostic tablet (read codes yourself)", "Діагностичний планшет (самостійно)", "Диагностический планшет (самостоятельно)", "Tablet diagnostyczny (samodzielnie)")),
    ("reifenm", "spec", 20, "h", ("Reifenmontier- und Wuchtmaschine", "Tyre changer & wheel balancer", "Шиномонтажний і балансувальний верстат", "Шиномонтажный и балансировочный станок", "Montażownica i wyważarka")),
    # Hilfe
    ("posit", "help", 10, "once", ("Fahrzeug auf der Hebebühne positionieren", "Positioning your car on the lift", "Встановлення авто на підйомник", "Установка авто на подъёмник", "Ustawienie auta na podnośniku")),
    ("berat", "help", 25, "once", ("Kurze Beratung (bis 15 Min.)", "Short advice (up to 15 min)", "Коротка консультація (до 15 хв)", "Короткая консультация (до 15 мин)", "Krótka porada (do 15 min)")),
    # Entsorgung
    ("altoel", "disp", 5, "once", ("Altöl bis 10 l (jeder weitere Liter 0,50 €)", "Used oil up to 10 l (each extra litre €0.50)", "Відпрацьоване масло до 10 л (кожен наступний літр 0,50 €)", "Отработанное масло до 10 л (каждый следующий литр 0,50 €)", "Olej przepracowany do 10 l (każdy kolejny litr 0,50 €)")),
    ("oelf", "disp", 1, "once", ("Ölfilter", "Oil filter", "Масляний фільтр", "Масляный фильтр", "Filtr oleju")),
    ("bremsfl", "disp", 5, "once", ("Bremsflüssigkeit", "Brake fluid", "Гальмівна рідина", "Тормозная жидкость", "Płyn hamulcowy")),
    ("kuehl", "disp", 5, "once", ("Kühlmittel", "Coolant", "Охолоджувальна рідина", "Охлаждающая жидкость", "Płyn chłodniczy")),
    ("reifen", "disp", 5, "wheel", ("Altreifen", "Old tyres", "Старі шини", "Старые шины", "Zużyte opony")),
    ("rest", "disp", None, "once", ("Restmüll (5–10 €)", "Mixed waste (€5–10)", "Змішане сміття (5–10 €)", "Смешанный мусор (5–10 €)", "Odpady zmieszane (5–10 €)")),
    ("metall", "disp", 0, "once", ("Metall und Karton", "Metal and cardboard", "Метал і картон", "Металл и картон", "Metal i karton")),
    # Parken
    ("park_out", "park", 5, "day", ("Stellplatz draußen", "Outdoor parking space", "Місце надворі", "Место на улице", "Miejsce na zewnątrz")),
    ("park_in", "park", 10, "day", ("Stellplatz in der Halle", "Parking inside the hall", "Місце в цеху", "Место в цеху", "Miejsce w hali")),
]

# Arbeiten für den Projekt-Planer: id, Name, Richtwert Stunden, Typ (lift/big/floor), empfohlene Extras
JOBS = [
    ("oel", ("Ölwechsel", "Oil change", "Заміна масла", "Замена масла", "Wymiana oleju"), 1, "lift", ["p_oel", "altoel", "oelf"]),
    ("brems", ("Bremsen vorne oder hinten", "Brakes front or rear", "Гальма передні або задні", "Тормоза передние или задние", "Hamulce przód lub tył"), 2, "lift", ["p_brems"]),
    ("bremsfl", ("Bremsflüssigkeit wechseln", "Brake fluid change", "Заміна гальмівної рідини", "Замена тормозной жидкости", "Wymiana płynu hamulcowego"), 1, "lift", ["entlfl", "bremsfl"]),
    ("reifen", ("Reifen wechseln & wuchten (4 Räder)", "Change & balance tyres (4 wheels)", "Перебортування і балансування (4 колеса)", "Перебортовка и балансировка (4 колеса)", "Wymiana i wyważenie opon (4 koła)"), 1, "floor", ["reifenm"]),
    ("fahrw", ("Stoßdämpfer & Federn", "Shock absorbers & springs", "Амортизатори і пружини", "Амортизаторы и пружины", "Amortyzatory i sprężyny"), 3, "lift", ["p_fahrw"]),
    ("auspuff", ("Auspuff wechseln", "Exhaust replacement", "Заміна вихлопної системи", "Замена выхлопной системы", "Wymiana wydechu"), 2, "lift", ["flex"]),
    ("zr", ("Zahnriemen", "Timing belt", "Ремінь ГРМ", "Ремень ГРМ", "Pasek rozrządu"), 4, "lift", ["p_zr", "kuehl"]),
    ("kupp", ("Kupplung wechseln", "Clutch replacement", "Заміна зчеплення", "Замена сцепления", "Wymiana sprzęgła"), 6, "lift", ["p_kupp", "getrh"]),
    ("motor", ("Motor aus- und einbauen", "Engine out and in", "Зняття і встановлення двигуна", "Снятие и установка двигателя", "Wymontowanie i montaż silnika"), 8, "lift", ["p_motor", "motorkran", "motorbr"]),
    ("hu", ("Auto für die HU vorbereiten", "Prepare for MOT (HU)", "Підготовка до техогляду (HU)", "Подготовка к техосмотру (HU)", "Przygotowanie do przeglądu (HU)"), 2, "lift", ["diag"]),
    ("camper", ("Wohnmobil / Transporter Wartung", "Camper / van service", "Обслуговування кемпера / буса", "Обслуживание кемпера / буса", "Serwis kampera / busa"), 2, "big", ["p_oel", "altoel", "oelf"]),
]

def name(tid, c):
    for t in TOOLS:
        if t[0] == tid:
            return t[4][L.index(c)]

def as_js(c):
    i = L.index(c)
    return {
        "tools": [{"id": t[0], "cat": t[1], "p": t[2], "u": t[3], "n": t[4][i]} for t in TOOLS],
        "cats": {k: v[i] for k, v in CATS.items()},
        "units": {k: v[i] for k, v in UNITS.items()},
        "jobs": [{"id": j[0], "n": j[1][i], "h": j[2], "t": j[3], "x": j[4]} for j in JOBS],
    }

def as_gs():
    # Name (de) und Preis für Apps Script
    return {t[0]: [t[4][0], t[2] if t[2] is not None else 0, t[3]] for t in TOOLS}
