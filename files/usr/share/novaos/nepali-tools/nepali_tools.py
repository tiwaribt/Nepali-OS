#!/usr/bin/env python3
"""NovaOS Nepali Tools library: BS<->AD calendar, converters, units.
Developed by ::Balram.Com.Np:: - An OS for all Nepali / सबै नेपालीका लागि OS
BS month-length table BS 2000-2090: factual calendar data as published in
nepali-calendar-js (Sheetal Giri, MIT License,
https://github.com/sheetalgiri/nepali-calendar-js); anchor BS 2000-01-01 =
AD 1943-04-14. See DATA-SOURCES.txt. All other code/text is original.
"""
import datetime, re

# Month lengths (Baisakh..Chaitra) per BS year, 2000-2090.
BS_MONTH_DAYS = {
2000:(30,32,31,32,31,30,30,30,29,30,29,31),2001:(31,31,32,31,31,31,30,29,30,29,30,30),
2002:(31,31,32,32,31,30,30,29,30,29,30,30),2003:(31,32,31,32,31,30,30,30,29,29,30,31),
2004:(30,32,31,32,31,30,30,30,29,30,29,31),2005:(31,31,32,31,31,31,30,29,30,29,30,30),
2006:(31,31,32,32,31,30,30,29,30,29,30,30),2007:(31,32,31,32,31,30,30,30,29,29,30,31),
2008:(31,31,31,32,31,31,29,30,30,29,29,31),2009:(31,31,32,31,31,31,30,29,30,29,30,30),
2010:(31,31,32,32,31,30,30,29,30,29,30,30),2011:(31,32,31,32,31,30,30,30,29,29,30,31),
2012:(31,31,31,32,31,31,29,30,30,29,30,30),2013:(31,31,32,31,31,31,30,29,30,29,30,30),
2014:(31,31,32,32,31,30,30,29,30,29,30,30),2015:(31,32,31,32,31,30,30,30,29,29,30,31),
2016:(31,31,31,32,31,31,29,30,30,29,30,30),2017:(31,31,32,31,31,31,30,29,30,29,30,30),
2018:(31,32,31,32,31,30,30,29,30,29,30,30),2019:(31,32,31,32,31,30,30,30,29,30,29,31),
2020:(31,31,31,32,31,31,30,29,30,29,30,30),2021:(31,31,32,31,31,31,30,29,30,29,30,30),
2022:(31,32,31,32,31,30,30,30,29,29,30,30),2023:(31,32,31,32,31,30,30,30,29,30,29,31),
2024:(31,31,31,32,31,31,30,29,30,29,30,30),2025:(31,31,32,31,31,31,30,29,30,29,30,30),
2026:(31,32,31,32,31,30,30,30,29,29,30,31),2027:(30,32,31,32,31,30,30,30,29,30,29,31),
2028:(31,31,32,31,31,31,30,29,30,29,30,30),2029:(31,31,32,31,32,30,30,29,30,29,30,30),
2030:(31,32,31,32,31,30,30,30,29,29,30,31),2031:(30,32,31,32,31,30,30,30,29,30,29,31),
2032:(31,31,32,31,31,31,30,29,30,29,30,30),2033:(31,31,32,32,31,30,30,29,30,29,30,30),
2034:(31,32,31,32,31,30,30,30,29,29,30,31),2035:(30,32,31,32,31,31,29,30,30,29,29,31),
2036:(31,31,32,31,31,31,30,29,30,29,30,30),2037:(31,31,32,32,31,30,30,29,30,29,30,30),
2038:(31,32,31,32,31,30,30,30,29,29,30,31),2039:(31,31,31,32,31,31,29,30,30,29,30,30),
2040:(31,31,32,31,31,31,30,29,30,29,30,30),2041:(31,31,32,32,31,30,30,29,30,29,30,30),
2042:(31,32,31,32,31,30,30,30,29,29,30,31),2043:(31,31,31,32,31,31,29,30,30,29,30,30),
2044:(31,31,32,31,31,31,30,29,30,29,30,30),2045:(31,32,31,32,31,30,30,29,30,29,30,30),
2046:(31,32,31,32,31,30,30,30,29,29,30,31),2047:(31,31,31,32,31,31,30,29,30,29,30,30),
2048:(31,31,32,31,31,31,30,29,30,29,30,30),2049:(31,32,31,32,31,30,30,30,29,29,30,30),
2050:(31,32,31,32,31,30,30,30,29,30,29,31),2051:(31,31,31,32,31,31,30,29,30,29,30,30),
2052:(31,31,32,31,31,31,30,29,30,29,30,30),2053:(31,32,31,32,31,30,30,30,29,29,30,30),
2054:(31,32,31,32,31,30,30,30,29,30,29,31),2055:(31,31,32,31,31,31,30,29,30,29,30,30),
2056:(31,31,32,31,32,30,30,29,30,29,30,30),2057:(31,32,31,32,31,30,30,30,29,29,30,31),
2058:(30,32,31,32,31,30,30,30,29,30,29,31),2059:(31,31,32,31,31,31,30,29,30,29,30,30),
2060:(31,31,32,32,31,30,30,29,30,29,30,30),2061:(31,32,31,32,31,30,30,30,29,29,30,31),
2062:(30,32,31,32,31,31,29,30,29,30,29,31),2063:(31,31,32,31,31,31,30,29,30,29,30,30),
2064:(31,31,32,32,31,30,30,29,30,29,30,30),2065:(31,32,31,32,31,30,30,30,29,29,30,31),
2066:(31,31,31,32,31,31,29,30,30,29,29,31),2067:(31,31,32,31,31,31,30,29,30,29,30,30),
2068:(31,31,32,32,31,30,30,29,30,29,30,30),2069:(31,32,31,32,31,30,30,30,29,29,30,31),
2070:(31,31,31,32,31,31,29,30,30,29,30,30),2071:(31,31,32,31,31,31,30,29,30,29,30,30),
2072:(31,32,31,32,31,30,30,29,30,29,30,30),2073:(31,32,31,32,31,30,30,30,29,29,30,31),
2074:(31,31,31,32,31,31,30,29,30,29,30,30),2075:(31,31,32,31,31,31,30,29,30,29,30,30),
2076:(31,32,31,32,31,30,30,30,29,29,30,30),2077:(31,32,31,32,31,30,30,30,29,30,29,31),
2078:(31,31,31,32,31,31,30,29,30,29,30,30),2079:(31,31,32,31,31,31,30,29,30,29,30,30),
2080:(31,32,31,32,31,30,30,30,29,29,30,30),2081:(31,31,32,32,31,30,30,30,29,30,30,30),
2082:(30,32,31,32,31,30,30,30,29,30,30,30),2083:(31,31,32,31,31,30,30,30,29,30,30,30),
2084:(31,31,32,31,31,30,30,30,29,30,30,30),2085:(31,32,31,32,30,31,30,30,29,30,30,30),
2086:(30,32,31,32,31,30,30,30,29,30,30,30),2087:(31,31,32,31,31,31,30,30,29,30,30,30),
2088:(30,31,32,32,30,31,30,30,29,30,30,30),2089:(30,32,31,32,31,30,30,30,29,30,30,30),
2090:(30,32,31,32,31,30,30,30,29,30,30,30)}
BS_ANCHOR_AD = datetime.date(1943, 4, 14)  # BS 2000-01-01
BS_MONTHS = ["Baisakh","Jestha","Asar","Shrawan","Bhadra","Ashwin","Kartik",
             "Mangsir","Poush","Magh","Falgun","Chaitra"]
BS_MONTHS_NE = ["बैशाख","जेठ","असार","साउन","भदौ","असोज","कात्तिक","मङ्सिर",
                "पुस","माघ","फागुन","चैत"]
WEEKDAYS_NE = ["सोमबार","मङ्गलबार","बुधबार","बिहीबार","शुक्रबार","शनिबार","आइतबार"]  # Mon..Sun


def bs_to_ad(y, m, d):
    if y not in BS_MONTH_DAYS or not 1 <= m <= 12 or not 1 <= d <= BS_MONTH_DAYS[y][m-1]:
        raise ValueError(f"BS date out of range/invalid: {y}-{m}-{d} (supported BS 2000-2090)")
    days = sum(sum(BS_MONTH_DAYS[yy]) for yy in range(2000, y)) \
        + sum(BS_MONTH_DAYS[y][:m-1]) + d - 1
    return BS_ANCHOR_AD + datetime.timedelta(days=days)


def ad_to_bs(ad):
    if isinstance(ad, str):
        ad = datetime.date.fromisoformat(ad)
    days = (ad - BS_ANCHOR_AD).days
    if days < 0:
        raise ValueError("AD date before BS 2000-01-01 (1943-04-14)")
    y = 2000
    while y <= 2090:
        yd = sum(BS_MONTH_DAYS[y])
        if days < yd:
            break
        days -= yd; y += 1
    if y > 2090:
        raise ValueError("AD date beyond BS 2090")
    m = 1
    while days >= BS_MONTH_DAYS[y][m-1]:
        days -= BS_MONTH_DAYS[y][m-1]; m += 1
    return (y, m, days + 1)


def fmt_bs(y, m, d):
    ad = bs_to_ad(y, m, d)
    return (f"{y}-{m:02d}-{d:02d} BS ({BS_MONTHS[m-1]} {d}, {y} / "
            f"{ne_digits(y)} {BS_MONTHS_NE[m-1]} {ne_digits(d)}) = {ad.isoformat()} AD "
            f"({ad.strftime('%A')} / {WEEKDAYS_NE[ad.weekday()]})")


def fmt_ad(ad):
    if isinstance(ad, str):
        ad = datetime.date.fromisoformat(ad)
    y, m, d = ad_to_bs(ad)
    return f"{ad.isoformat()} AD ({ad.strftime('%A')}) = " + fmt_bs(y, m, d).split(" = ")[0]


def calendar_month(y, m):
    """Text month view: BS day with AD date, Sunday-first weeks."""
    first = bs_to_ad(y, m, 1)
    ndays = BS_MONTH_DAYS[y][m-1]
    lines = [f"{BS_MONTHS_NE[m-1]} {ne_digits(y)} BS / {BS_MONTHS[m-1]} {y} BS"
             f"  (AD {first.isoformat()} .. {(first+datetime.timedelta(days=ndays-1)).isoformat()})",
             "आइत      सोम      मङ्गल    बुध      बिही     शुक्र    शनि",
             "Sun      Mon      Tue      Wed      Thu      Fri      Sat"]
    cells = [""] * ((first.weekday() + 1) % 7)
    for d in range(1, ndays + 1):
        ad = first + datetime.timedelta(days=d - 1)
        cells.append(f"{ne_digits(d)}/{ad.day}")
    for i in range(0, len(cells), 7):
        lines.append("".join(f"{c:<9}" for c in cells[i:i+7]).rstrip())
    lines.append("(BS day in Nepali digits / AD day)")
    return "\n".join(lines)


def fiscal_year_bs(y, m, d=1):
    """Nepal fiscal year starts Shrawan 1 (month 4)."""
    fy = y if m >= 4 else y - 1
    return f"FY {fy}/{(fy+1) % 100:02d} BS (आर्थिक वर्ष {ne_digits(fy)}/{ne_digits((fy+1)%100)})"


def age(birth_ad, on_ad=None):
    b = datetime.date.fromisoformat(birth_ad) if isinstance(birth_ad, str) else birth_ad
    o = on_ad or datetime.date.today()
    if isinstance(o, str):
        o = datetime.date.fromisoformat(o)
    years = o.year - b.year - ((o.month, o.day) < (b.month, b.day))
    anchor = b.replace(year=b.year + years) if not (b.month == 2 and b.day == 29) \
        else b.replace(year=b.year + years, day=28)
    months = (o.year - anchor.year) * 12 + o.month - anchor.month - (o.day < anchor.day)
    m_anchor = anchor
    for _ in range(months):
        m_anchor = (m_anchor.replace(day=28) + datetime.timedelta(days=4)).replace(
            day=min(b.day, 28))
    days = (o - m_anchor).days
    return f"{years} years, {months} months, {days} days ({(o-b).days} days total); BS birth: {fmt_ad(b)}"


HOLIDAYS = [
    ("Baisakh 1", "Nepali New Year / नयाँ वर्ष"), ("Baisakh Purnima", "Buddha Jayanti / बुद्ध जयन्ती"),
    ("Jestha 15", "Republic Day / गणतन्त्र दिवस"), ("Shrawan Purnima", "Janai Purnima / जनै पूर्णिमा"),
    ("Bhadra (varies)", "Gaijatra, Krishna Janmashtami, Teej / गाइजात्रा, कृष्ण जन्माष्टमी, तीज"),
    ("Ashwin Shukla Paksha", "Dashain (Ghatasthapana..Kojagrat Purnima) / दशैं"),
    ("Kartik (varies)", "Tihar / Deepawali, Chhath / तिहार, छठ"),
    ("Poush 10 (Dec 25)", "Christmas / क्रिसमस"), ("Poush 15", "Tamu Lhosar / तमु ल्होसार"),
    ("Poush 27", "Prithvi Jayanti / पृथ्वी जयन्ती"), ("Magh 1", "Maghe Sankranti / माघे सङ्क्रान्ति"),
    ("Magh (varies)", "Sonam Lhosar / सोनाम ल्होसार"), ("Magh 16", "Shahid Diwas / सहिद दिवस"),
    ("Falgun 7", "Democracy Day / प्रजातन्त्र दिवस"), ("Falgun (varies)", "Mahashivaratri, Gyalpo Lhosar, Holi / महाशिवरात्रि, ग्याल्पो ल्होसार, होली"),
    ("Chaitra (varies)", "Ghode Jatra, Ram Nawami, Chaite Dashain / घोडे जात्रा, राम नवमी, चैते दशैं"),
]


def holidays_text():
    return ("Major Nepal public holidays (मुख्य सार्वजनिक बिदा) — lunar/festival "
            "dates vary every year; always confirm with the official government "
            "holiday notice (राजपत्र/गृह मन्त्रालय) for the exact year:\n" +
            "\n".join(f"  {a:<22} {b}" for a, b in HOLIDAYS))


# ---------------- digits / numbers ----------------
NE_DIGITS = "०१२३४५६७८९"
def ne_digits(s):
    return "".join(NE_DIGITS[int(c)] if c.isdigit() else c for c in str(s))
def en_digits(s):
    return "".join(str(NE_DIGITS.index(c)) if c in NE_DIGITS else c for c in str(s))

_NUM = ("शून्य एक दुई तीन चार पाँच छ सात आठ नौ दश एघार बाह्र तेह्र चौध पन्ध्र सोह्र सत्र अठार "
"उन्नाइस बीस एक्काइस बाइस तेइस चौबीस पच्चीस छब्बीस सत्ताइस अट्ठाइस उनन्तीस तीस एकतीस बत्तीस "
"तेत्तीस चौँतीस पैँतीस छत्तीस सैँतीस अडतीस उनन्चालीस चालीस एकचालीस बयालीस त्रिचालीस चवालीस "
"पैँतालीस छयालीस सच्चालीस अड्चालीस उनन्चास पचास एकाउन्न बाउन्न त्रिपन्न चौवन्न पचपन्न छपन्न "
"सन्ताउन्न अठाउन्न उनन्साठी साठी एकसठ्ठी बयसठ्ठी त्रिसठ्ठी चौसठ्ठी पैंसठ्ठी छयसठ्ठी सतसठ्ठी "
"अडसठ्ठी उनन्सत्तरी सत्तरी एकहत्तर बहत्तर त्रिहत्तर चौहत्तर पचहत्तर छयहत्तर सतहत्तर अठहत्तर "
"उनासी असी एकासी बयासी त्रियासी चौरासी पचासी छयासी सतासी अठासी उनान्नब्बे नब्बे एकान्नब्बे "
"बयान्नब्बे त्रियान्नब्बे चौरान्नब्बे पन्चान्नब्बे छयान्नब्बे सन्तान्नब्बे अन्ठान्नब्बे उनान्सय").split()

def number_to_nepali_words(n):
    n = int(n)
    if n < 0:
        return "ऋण " + number_to_nepali_words(-n)
    if n < 100:
        return _NUM[n]
    parts = []
    for value, name in [(10**7, "करोड"), (10**5, "लाख"), (1000, "हजार"), (100, "सय")]:
        if n >= value:
            q, n = divmod(n, value)
            parts.append((number_to_nepali_words(q) + " " + name) if q > 1 or value > 100
                         else ("एक " + name if value > 100 else "सय"))
    if n:
        parts.append(_NUM[n])
    return " ".join(parts)

def npr_format(amount):
    """South-Asian (lakh/crore) grouping, e.g. 1234567 -> रु. १२,३४,५६७"""
    a = float(amount)
    neg = a < 0; a = abs(a)
    whole, frac = int(a), round((a - int(a)) * 100)
    if frac == 100:
        whole += 1; frac = 0
    s = str(whole)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:]); head = head[:-2]
        if head:
            groups.insert(0, head)
        s = ",".join(groups + [tail])
    out = f"रु. {ne_digits(s)}"
    if frac:
        out += "." + ne_digits(f"{frac:02d}")
    return ("-" + out) if neg else out

# ---------------- units ----------------
def ropani_to_area(ropani=0, aana=0, paisa=0, daam=0):
    sqm = ropani * 508.72 + aana * 31.795 + paisa * 7.94875 + daam * 1.9871875
    return sqm, sqm * 10.7639
def area_to_ropani(sqm):
    total_daam = sqm / 1.9871875
    total_daam=round(total_daam,6)
    r, rem = divmod(int(total_daam), 256); a, rem = divmod(rem, 16)
    p, d = divmod(rem, 4)
    return r, a, p, d + (total_daam - int(total_daam))
def bigha_to_area(bigha=0, kattha=0, dhur=0):
    sqm = bigha * 6772.63 + kattha * 338.6315 + dhur * 16.931575
    return sqm, sqm * 10.7639
def area_to_bigha(sqm):
    total_dhur = round(sqm / 16.931575, 6)
    b, rem = divmod(int(total_dhur), 400); k, d = divmod(rem, 20)
    return b, k, d + (total_dhur - int(total_dhur))
def tola_to_gram(tola):
    return tola * 11.6638
def gram_to_tola(gram):
    return gram / 11.6638

# ---------------- Roman Nepali <-> Unicode ----------------
_CONS = [("chhya","क्ष"),("ksh","क्ष"),("gya","ज्ञ"),("chh","छ"),("kh","ख"),("gh","घ"),
("ng","ङ"),("ch","च"),("jh","झ"),("th","थ"),("dh","ध"),("ph","फ"),("bh","भ"),("sh","श"),
("k","क"),("g","ग"),("c","च"),("j","ज"),("t","त"),("d","द"),("n","न"),("p","प"),("f","फ"),
("b","ब"),("m","म"),("y","य"),("r","र"),("l","ल"),("w","व"),("v","व"),("s","स"),("h","ह"),
("x","क्ष"),("z","ज")]
_VOW = [("aa","आ","ा"),("ee","ई","ी"),("ii","ई","ी"),("oo","ऊ","ू"),("uu","ऊ","ू"),
("ai","ऐ","ै"),("au","औ","ौ"),("a","अ",""),("i","इ","ि"),("u","उ","ु"),("e","ए","े"),("o","ओ","ो")]
# retroflex capitals typed in Roman: T ठ D ड N ण (keep case-sensitive pre-pass)
_RETRO = {"T":"ठ","D":"ड","N":"ण"}

def _match(table, s, i):
    for item in table:
        if s.startswith(item[0], i):
            return item
    return None

def roman_to_unicode(text):
    """Approximate Roman Nepali -> Devanagari. e.g. 'mero naam' -> मेरो नाम."""
    out_words = []
    for word in re.split(r"(\s+)", text):
        if not word or word.isspace():
            out_words.append(word); continue
        s, i, out, pending = word, 0, "", None  # pending consonant awaiting vowel
        while i < len(s):
            if s[i] in _RETRO and s[i].isupper():
                cons, ln = _RETRO[s[i]], 1
                if pending: out += pending + "्"
                pending = cons; i += ln; continue
            low = s[i:].lower()
            c = _match(_CONS, low, 0)
            v = _match(_VOW, low, 0)
            if c and (not v or len(c[0]) >= 2 or low[0] not in "aeiou"):
                if pending: out += pending + "्"
                pending = c[1]; i += len(c[0]); continue
            if v:
                if pending:
                    out += pending + v[2]; pending = None
                else:
                    out += v[1]
                i += len(v[0]); continue
            if pending: out += pending; pending = None
            out += ne_digits(s[i]) if s[i].isdigit() else s[i]; i += 1
        if pending:
            out += pending  # word-final consonant: no halant (नाम, घर)
        out_words.append(out)
    return "".join(out_words)

_U2R_CONS = {"क":"k","ख":"kh","ग":"g","घ":"gh","ङ":"ng","च":"ch","छ":"chh","ज":"j","झ":"jh",
"ञ":"ny","ट":"T","ठ":"Th","ड":"D","ढ":"Dh","ण":"N","त":"t","थ":"th","द":"d","ध":"dh","न":"n",
"प":"p","फ":"ph","ब":"b","भ":"bh","म":"m","य":"y","र":"r","ल":"l","व":"w","श":"sh","ष":"sh",
"स":"s","ह":"h"}
_U2R_VOW = {"अ":"a","आ":"aa","इ":"i","ई":"ee","उ":"u","ऊ":"oo","ऋ":"ri","ए":"e","ऐ":"ai","ओ":"o","औ":"au"}
_U2R_MATRA = {"ा":"aa","ि":"i","ी":"ee","ु":"u","ू":"oo","ृ":"ri","े":"e","ै":"ai","ो":"o","ौ":"au",
"ं":"n","ँ":"n","ः":"h"}

def unicode_to_roman(text):
    out, i = "", 0
    while i < len(text):
        ch = text[i]
        if ch in _U2R_CONS:
            nxt = text[i+1] if i + 1 < len(text) else ""
            if nxt == "्":
                out += _U2R_CONS[ch]; i += 2
            elif nxt in _U2R_MATRA and nxt not in "ंँः":
                out += _U2R_CONS[ch] + _U2R_MATRA[nxt]; i += 2
            else:
                # inherent 'a', dropped word-finally (approx.)
                final = (i + 1 >= len(text)) or text[i+1].isspace()
                out += _U2R_CONS[ch] + ("" if final else "a"); i += 1
        elif ch in _U2R_VOW:
            out += _U2R_VOW[ch]; i += 1
        elif ch in _U2R_MATRA:
            out += _U2R_MATRA[ch]; i += 1
        elif ch in NE_DIGITS:
            out += en_digits(ch); i += 1
        elif ch == "्":
            i += 1
        else:
            out += ch; i += 1
    return out

# ---------------- Preeti <-> Unicode ----------------
# Standard Preeti (legacy font) keyboard mapping, core set. The ि matra is
# typed BEFORE its consonant in Preeti; रेफ (र्) is '{' after the consonant.
_PREETI = {  # unicode char -> preeti key(s)
"अ":"c","आ":"cf","इ":"O","ई":"O{","उ":"p","ऊ":"pm","ए":"P","ऐ":"P]","ओ":"cf]","औ":"cf}",
"क":"s","ख":"v","ग":"u","घ":"3","ङ":"ª","च":"r","छ":"5","ज":"h","झ":"em","ञ":"`",
"ट":"6","ठ":"7","ड":"8","ढ":"9","ण":"0","त":"t","थ":"y","द":"b","ध":"w","न":"g",
"प":"k","फ":"km","ब":"a","भ":"e","म":"d","य":"o","र":"/","ल":"n","व":"j","श":"z",
"ष":"if","स":";","ह":"x","क्ष":"If","त्र":"q","ज्ञ":"1","श्र":">",
"ा":"f","ी":"L","ु":"'","ू":'"',"ृ":"[","े":"]","ै":"}","ो":"f]","ौ":"f}",
"्":"\\","ं":"+","ँ":"F","ः":"M","।":"_","१":"!","२":"@","३":"#","४":"$","५":"%",
"६":"^","७":"&","८":"*","९":"(","०":")",
# half forms
"क्":"S","ख्":"V","ग्":"U","च्":"R","ज्":"H","ण्":")","त्":"T","थ्":"Y","ध्":"W",
"न्":"G","प्":"K","ब्":"A","भ्":"E","म्":"D","ल्":"N","व्":"J","श्":"Z","स्":":","ह्":"X",
"ङ्":"Í","ञ्":"~","ट्ट":"§","द्ध":"4","द्य":"B","द्व":"å","रु":"?","रू":"¿","ह्म":"¥","ह्र":"«"}
_PREETI_REV = {}
for _u, _p in _PREETI.items():
    _PREETI_REV.setdefault(_p, _u)
_PREETI_REV.update({"l":"ि","cf]":"ओ","cf}":"औ","P]":"ऐ","O{":"ई","km":"फ","em":"झ",
"If":"क्ष","if":"ष","q":"त्र",">":"श्र","1":"ज्ञ"})

def unicode_to_preeti(text):
    out, i = "", 0
    while i < len(text):
        # ि moves before its consonant cluster
        m = re.match(r"([क-ह]्)*[क-ह]ि", text[i:])
        if m:
            cluster = m.group(0)
            out += "l" + unicode_to_preeti(cluster[:-1]); i += len(cluster); continue
        if text.startswith("र्", i) and i + 2 < len(text):  # reph after next cons.
            m2 = re.match(r"र्((?:[क-ह]्)*[क-ह](?:[ा-ौ]|[ंँः])?)", text[i:])
            if m2:
                out += unicode_to_preeti(m2.group(1)) + "{"; i += len(m2.group(0)); continue
        m3 = re.match(r"([क-ह])्र", text[i:])
        if m3 and m3.group(1) in _PREETI and not text.startswith("त्र", i):
            out += _PREETI[m3.group(1)] + "|"; i += 3; continue
        matched = False
        for ln in (3, 2, 1):
            chunk = text[i:i+ln]
            if chunk in _PREETI:
                out += _PREETI[chunk]; i += ln; matched = True; break
        if not matched:
            out += text[i]; i += 1
    return out

def preeti_to_unicode(text):
    # tokenize longest-first, then fix ि order and reph
    tokens, i = [], 0
    keys = sorted(_PREETI_REV, key=len, reverse=True)
    while i < len(text):
        for k in keys:
            if text.startswith(k, i):
                tokens.append(_PREETI_REV[k]); i += len(k); break
        else:
            if text[i] == "l":
                tokens.append("ि")
            elif text[i] == "{":
                tokens.append("र्")  # reph marker, fixed below
            elif text[i] == "|":
                tokens.append("्र")
            else:
                tokens.append(text[i])
            i += 1
    out, i = "", 0
    while i < len(tokens):
        if tokens[i] == "ि" and i + 1 < len(tokens):  # ि after consonant cluster
            j = i + 1
            cluster = ""
            while j < len(tokens) and (tokens[j].endswith("्") or
                   (len(tokens[j]) == 1 and "क" <= tokens[j] <= "ह") or tokens[j] in ("क्ष","त्र","ज्ञ","श्र")):
                cluster += tokens[j]; j += 1
                if not cluster.endswith("्"):
                    break
            out += cluster + "ि"; i = j; continue
        if tokens[i] == "र्":  # reph: move before previous consonant cluster
            m = re.search(r"((?:[क-ह]्)*[क-ह](?:[ा-ौ])?)$", out)
            if m:
                out = out[:m.start()] + "र्" + m.group(1)
            else:
                out += "र्"
            i += 1; continue
        out += tokens[i]; i += 1
    return out

if __name__ == "__main__":
    import sys
    print(fmt_ad(sys.argv[1]) if len(sys.argv) > 1 else fmt_ad(datetime.date.today()))
