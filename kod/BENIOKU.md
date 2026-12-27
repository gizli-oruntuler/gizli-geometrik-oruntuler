# Hesaplama kodu

Rapordaki Tablo 2, Tablo 5–14 (alle_tabellen.py) ve Veri Seti B ile Tablo 15 (motive.py, şekiller: abbildung_B.py) bu kodla üretilir.

    python alle_tabellen.py

Yalnızca Python 3 (3.8 veya üstü) gerekir; ek paket yoktur. Çalışma süresi birkaç dakikadır.
Sonuçlar `tabellen/` klasörüne CSV olarak yazılır (Excel ile açılabilir).
Rastgele örneklemler sabit başlangıç değerleri (seed) kullanır, bu yüzden her çalıştırmada aynı sayılar çıkar.

- `zkp/core.py`: simetri grupları, yörüngeler, kart ve karıştırma formülleri, çözüm sayacı
- `alle_tabellen.py`: bütün tabloları hesaplar

- `zkp/denetim.py`: raporun 4.6 bölümündeki denetimler (Türkçe)

    python3 -m zkp.denetim

Bu komut yaklaşık 2–3 dakikada üç CSV yazar:
- `tabellen/denetim_dogrular.csv`: uzunluğu 1–9 olan bütün doğrular ve bütün ipuçları (65 944 çift). Ruangwises'in (2023) üç aşaması kanıtlayıcının bütün seçenekleriyle denenir. Sonuç: 1 022 geçerli, 64 922 geçersiz çift; hatalı kabul ve hatalı ret yok. Retler 60 091 / 1 722 / 3 109 çiftte 1. / 2. / 3. aşamada gerçekleşir.
- `tabellen/denetim_aktarim.csv`: n = 2–6, dokuz alt grup, bütün G-değişmez boyamalar (5 129 694); aktarım teoreminde ihlal yok.
- `tabellen/denetim_karsi_deneme.csv`: değişmezlik şartı olmadan n ≤ 4 (594 576 boyama); 95 936'sında temsilci ipuçları grupla çelişir, kalan 498 640'ın 492 488'inde ihlal görülür. Yani test hataları yakalayabilmektedir.

`R_denetim/` klasörü: aynı denetimlerin R ile bağımsız olarak yazılmış sürümü (`Rscript Denetim.R`, R 4.5.0, ek paket gerekmez) ve çıktıları. Python ve R sonuçları 65 944 çiftin her birinde, ret aşaması dahil, ve aktarım tablosunun her satırında aynıdır.

`odunlesim_siniri.py`: Bölüm 4.5'teki ödünleşim sınırının (H3c) n = 2–40 için sayımla denetimi. `python3 odunlesim_siniri.py` birkaç saniyede çalışır; ihlal bulunmaz, ödünleşim “önce satırlar” kuralında n = 7'den, dengeli seçimde n = 9'dan itibaren bütün gruplarda vardır.
