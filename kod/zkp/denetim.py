"""Raporun 4.6 bölümündeki denetim hesapları (Türkçe sürüm).

1. Doğru denetimi (Ruangwises, 2023, Bölüm 3): Uzunluğu 1 ile 9 arasındaki
   her ikili doğru ve bu uzunluğa sığan her ipucu dizisi için, kanıtlayıcının
   modelde izin verilen bütün seçenekleri tam aramayla denenir. Denetlenen
   özellik: Doğrulayıcı ancak ve ancak doğru ipucunu sağlıyorsa kabul eder
   (hatalı kabul yok, hatalı ret yok). Reddedilen her çift için, başarılı bir
   seçimin ilk hangi aşamada ortadan kalktığı da kaydedilir.

2. Aktarım teoremi (Teorem 2): n = 2–6, D4'ün özdeşlik dışındaki dokuz alt
   grubu ve bütün G-değişmez boyamalar için "R'deki her doğru ipucunu
   sağlıyorsa bütün doğrular sağlar" önermesi sınanır. Karşı deneme olarak
   aynı sınama, değişmezlik şartı olmadan n ≤ 4 için bütün boyamalarda
   yinelenir; orada ihlaller görülmelidir.

Yalnızca Python standart kütüphanesi kullanılır.
Çalıştırma (kod klasöründe):  python3 -m zkp.denetim
"""
from functools import lru_cache
from itertools import product
from .core import clue_of

SIYAH, BEYAZ, DENETLENDI, ISARET = "C", "H", "S", "D"   # ♣, ♡, ♠, ♢


def ipucu_dizileri(n):
    """Uzunluğu n olan bir doğruya sığan bütün blok dizileri (boş dizi dahil)."""
    sonuc = [()]

    def ekle(onek, kullanilan):
        for x in range(1, n + 1):
            gerekli = kullanilan + x + (1 if onek else 0)
            if gerekli <= n:
                yeni = onek + (x,)
                sonuc.append(yeni)
                ekle(yeni, gerekli)
    ekle((), 0)
    return sonuc


def dogru_denetimi(bitler, ipucu):
    """Kanıtlayıcının doğrulayıcıyı kabule götüren bir seçimi var mı?

    Dönüş: (kabul, aşama). Kabul edilirse aşama 0; aksi hâlde başarılı bir
    seçimin ilk ortadan kalktığı aşama (1, 2 ya da 3).

    Model (Ruangwises, 2023): ♡ a1 … an ♡ ♢ dizisi döngüseldir.
    1. aşama: Her x_i bloğu için kanıtlayıcı (seçilmiş kesmeyle) bir başlangıç
       konumu seçer; j … j+x_i−1 açılır (hepsi ♣ olmalı), j−1 ve j+x_i açılır
       (ikisi de ♡ olmalı); ♣ kartlar ♠ olur.
    2. aşama: n − Σx − k + 1 kez kanıtlayıcı bir kart seçer; ♡ olmalıdır ve
       çıkarılır.
    3. aşama: Dizi ♢'den sonra okunur ve ♡ ♠^x1 ♡ … ♠^xk ♡ ♢ olmalıdır.
    """
    n = len(bitler)
    dizi0 = (BEYAZ,) + tuple(SIYAH if b else BEYAZ for b in bitler) + (BEYAZ, ISARET)
    k, X = len(ipucu), sum(ipucu)
    cikarma = n - X - k + 1
    hedef = [BEYAZ]
    for x in ipucu:
        hedef += [DENETLENDI] * x + [BEYAZ]
    hedef = tuple(hedef + [ISARET])
    durum = {"asama1_tamam": False, "asama2_tamam": False}

    @lru_cache(maxsize=None)
    def asama2(dizi, r):
        if r == 0:
            durum["asama2_tamam"] = True
            i = dizi.index(ISARET)
            return dizi[i + 1:] + dizi[:i + 1] == hedef
        return any(dizi[j] == BEYAZ and asama2(dizi[:j] + dizi[j + 1:], r - 1) for j in range(len(dizi)))

    @lru_cache(maxsize=None)
    def asama1(dizi, i):
        if i == k:
            durum["asama1_tamam"] = True
            return cikarma >= 0 and asama2(dizi, cikarma)
        L, x = len(dizi), ipucu[i]
        if x + 2 > L:
            return False
        for j in range(L):
            if all(dizi[(j + t) % L] == SIYAH for t in range(x)) and dizi[(j - 1) % L] == BEYAZ and dizi[(j + x) % L] == BEYAZ:
                d = list(dizi)
                for t in range(x):
                    d[(j + t) % L] = DENETLENDI
                if asama1(tuple(d), i + 1):
                    return True
        return False

    if asama1(dizi0, 0):
        return True, 0
    if not durum["asama1_tamam"]:
        return False, 1
    if not durum["asama2_tamam"]:
        return False, 2
    return False, 3


def dogrulari_denetle(en_uzun=9):
    satirlar = []
    for n in range(1, en_uzun + 1):
        ipuclari = ipucu_dizileri(n)
        sayac = dict(n=n, ipucu_dizisi=len(ipuclari), cift=0, gecerli=0, gecersiz=0,
                     hatali_kabul=0, hatali_ret=0, ret_asama1=0, ret_asama2=0, ret_asama3=0)
        for bitler in product((0, 1), repeat=n):
            gercek = tuple(clue_of(list(bitler)))
            for ipucu in ipuclari:
                sayac["cift"] += 1
                kabul, asama = dogru_denetimi(bitler, ipucu)
                gecerli = (ipucu == gercek)
                sayac["gecerli" if gecerli else "gecersiz"] += 1
                if kabul and not gecerli:
                    sayac["hatali_kabul"] += 1
                if gecerli and not kabul:
                    sayac["hatali_ret"] += 1
                if not kabul:
                    sayac[f"ret_asama{asama}"] += 1
        satirlar.append(sayac)
    return satirlar


GRUPLAR = {  # D1 ve D1' için iki konum ayrı ayrı
    "C2": ["I", "R180"], "D1_dikey": ["I", "V"], "D1_yatay": ["I", "H"], "D1'_ana": ["I", "T"], "D1'_yan": ["I", "A"],
    "D2": ["I", "R180", "V", "H"], "D2'": ["I", "R180", "T", "A"], "C4": ["I", "R90", "R180", "R270"],
    "D4": ["I", "R90", "R180", "R270", "V", "H", "T", "A"]}


def _donusumler(n):
    return {"I": lambda i, j: (i, j), "R90": lambda i, j: (j, n - 1 - i), "R180": lambda i, j: (n - 1 - i, n - 1 - j),
            "R270": lambda i, j: (n - 1 - j, i), "V": lambda i, j: (i, n - 1 - j), "H": lambda i, j: (n - 1 - i, j),
            "T": lambda i, j: (j, i), "A": lambda i, j: (n - 1 - j, n - 1 - i)}


def _yorungeler(ogeler, gs, f):
    gorulen, yorungeler = set(), []
    for x in ogeler:
        if x in gorulen:
            continue
        o = sorted({f(g, x) for g in gs})
        yorungeler.append(o)
        gorulen.update(o)
    return yorungeler


def _hazirla(n, adlar):
    m = _donusumler(n)
    gs = [m[x] for x in adlar]
    dogrular = [("s", i) for i in range(n)] + [("t", j) for j in range(n)]   # s: satır, t: sütun
    hucreleri = lambda l: [(l[1], t) if l[0] == "s" else (t, l[1]) for t in range(n)]

    def goruntu(g, l):
        cs = [g(*z) for z in hucreleri(l)]
        if cs[0][0] == cs[-1][0]:
            return ("s", cs[0][0]), cs[0][1] != 0
        return ("t", cs[0][1]), cs[0][0] != 0
    hyor = _yorungeler([(i, j) for i in range(n) for j in range(n)], gs, lambda g, z: g(*z))
    dyor = _yorungeler(dogrular, gs, lambda g, l: goruntu(g, l)[0])
    R = [sorted(o, key=lambda l: (l[0] != "s", l[1]))[0] for o in dyor]
    tum = ipucu_dizileri(n)
    secenek = []
    for r in R:
        uygun = []
        for ip in tum:
            if all(not (goruntu(g, r)[0] == r and goruntu(g, r)[1] and ip != ip[::-1]) for g in gs):
                uygun.append(ip)
        secenek.append(uygun)

    def genislet(temsilci_ipuclari):
        tam = {}
        for r, ip in zip(R, temsilci_ipuclari):
            for g in gs:
                t, ters = goruntu(g, r)
                tam[t] = ip[::-1] if ters else ip
        return tam
    return dogrular, hucreleri, hyor, R, secenek, genislet


def aktarimi_denetle(en_buyuk_n=6):
    satirlar = []
    for n in range(2, en_buyuk_n + 1):
        for ad, adlar in GRUPLAR.items():
            dogrular, hucreleri, hyor, R, secenek, genislet = _hazirla(n, adlar)
            boyama = varsayim = ihlal = 0
            for maske in range(1 << len(hyor)):
                M = [[0] * n for _ in range(n)]
                for k, o in enumerate(hyor):
                    if (maske >> k) & 1:
                        for (i, j) in o:
                            M[i][j] = 1
                ip = {l: tuple(clue_of([M[a][b] for (a, b) in hucreleri(l)])) for l in dogrular}
                boyama += 1
                tem = [ip[r] for r in R]
                if all(x in s for x, s in zip(tem, secenek)):
                    varsayim += 1
                    tam = genislet(tem)
                    ihlal += any(tam[l] != ip[l] for l in dogrular)
            satirlar.append(dict(n=n, grup=ad, hucre_yorungesi=len(hyor), temsilci_dogru=len(R),
                                 degismez_boyama=boyama, varsayim_saglanan=varsayim, ihlal=ihlal))
    return satirlar


def karsi_deneme(en_buyuk_n=4):
    """Değişmezlik şartı olmadan bütün boyamalar: ihlaller görülmelidir."""
    satirlar = []
    for n in range(2, en_buyuk_n + 1):
        for ad, adlar in GRUPLAR.items():
            dogrular, hucreleri, hyor, R, secenek, genislet = _hazirla(n, adlar)
            toplam = celiskili = varsayim = ihlal = 0
            for maske in range(1 << (n * n)):
                M = [[(maske >> (i * n + j)) & 1 for j in range(n)] for i in range(n)]
                ip = {l: tuple(clue_of([M[a][b] for (a, b) in hucreleri(l)])) for l in dogrular}
                toplam += 1
                tem = [ip[r] for r in R]
                if not all(x in s for x, s in zip(tem, secenek)):
                    celiskili += 1
                    continue
                varsayim += 1
                tam = genislet(tem)
                ihlal += any(tam[l] != ip[l] for l in dogrular)
            satirlar.append(dict(n=n, grup=ad, boyama=toplam, temsilci_ipucu_celiskili=celiskili,
                                 varsayim_saglanan=varsayim, ihlal=ihlal))
    return satirlar


if __name__ == "__main__":
    import csv, os
    klasor = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tabellen")
    a, b, c = dogrulari_denetle(9), aktarimi_denetle(6), karsi_deneme(4)
    for ad, satir in (("denetim_dogrular.csv", a), ("denetim_aktarim.csv", b), ("denetim_karsi_deneme.csv", c)):
        with open(os.path.join(klasor, ad), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(satir[0]))
            w.writeheader(); w.writerows(satir)
    T = lambda rows, k: sum(r[k] for r in rows)
    print("Doğru denetimi: çift", T(a, "cift"), "geçerli", T(a, "gecerli"), "geçersiz", T(a, "gecersiz"),
          "hatalı kabul", T(a, "hatali_kabul"), "hatalı ret", T(a, "hatali_ret"),
          "| ret aşaması 1/2/3:", T(a, "ret_asama1"), T(a, "ret_asama2"), T(a, "ret_asama3"))
    print("Aktarım teoremi: değişmez boyama", T(b, "degismez_boyama"), "varsayım sağlanan", T(b, "varsayim_saglanan"),
          "ihlal", T(b, "ihlal"))
    print("Karşı deneme (n ≤ 4): boyama", T(c, "boyama"), "temsilci ipuçları çelişkili", T(c, "temsilci_ipucu_celiskili"),
          "varsayım sağlanan", T(c, "varsayim_saglanan"), "ihlal", T(c, "ihlal"))
