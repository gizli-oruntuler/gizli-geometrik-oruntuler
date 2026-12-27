# Gizli Geometrik Örüntüler

Gizli bir desenin, desen gösterilmeden doğrulanması için kart tabanlı bir sıfır bilgi ispatı ve simetrinin bu ispatın kart ve karıştırma sayısını nasıl azalttığı.

TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri · Matematik · Algoritma Tasarımı ve Uygulamaları

Proje sitesi (tanıtım videosu, hesaplayıcı ve motif galerisi): https://claude.ai/artifact/N6x4HVwx8VBBfGtMiLb5o4

## Klasörler

| Klasör | İçerik |
|---|---|
| `baski/` | Kart şablonu (A4, gerçek boyut), 3B baskı parçaları (STL), bunları üreten Python kodu, önizleme |
| `kod/` | Rapordaki tabloları hesaplayan Python kodu, bağımsız R denetimi, CSV veri setleri |
| `tanitim/` | 70 saniyelik tanıtım videosu (sessiz, Türkçe altyazılı) |

## Seti kendi okulunuzda kurmak

**Kartlar.** `baski/Kart_Sablonu_A4.pdf` dosyasını kartona gerçek boyutta (ölçeklendirmeden) basın. Set 36 ♣, 45 ♥, 9 ♠ ve 9 ♦ karttan oluşur; kart ölçüsü 66 × 91 mm'dir. Kartları sırtları aynı, opak kılıflara koyun.

**3B baskı.**

| Parça | Dosya | Adet | Ölçü (mm) | PLA (yaklaşık) | Süre (yaklaşık) |
|---|---|---|---|---|---|
| Tahta modülü | `tahta_modulu.stl` | 12 | 158 × 113 × 4 | 47 g / adet | 3–5,5 sa / adet |
| Döner tabla | `doner_tabla.stl` | 1 | 202 × 202 × 40 | 200 g | 13–23 sa |
| Taban | `taban.stl` | 1 | 90 × 90 × 14 | 20 g | 1,5–2,5 sa |
| Kapak (isteğe bağlı) | `kapak.stl` | 1 | | | |

Önce bir tahta modülü basıp kılıflı kartın göze rahat oturduğunu ve iki modülün birbirine takıldığını kontrol edin; sonra kalan parçaları basın.

Yazıcı ayarları: PLA, nozul 0,4 mm, katman 0,2 mm, doluluk %15, destek yok; döner tabla ve kapakta kenar (brim) açık. Baskı tablası en az 220 × 220 mm olmalıdır. Yerleşim: tahta modülü düz yüzü altta, döner tabla kanatları üstte, taban mili üstte, kapak kapalı yüzü altta.

## Hesaplamaları yeniden üretmek

Yalnızca Python 3.8 veya üstü gerekir; ek paket yoktur.

    cd kod
    python3 alle_tabellen.py        # tablolar, birkaç dakika
    python3 -m zkp.denetim          # doğruluk denetimleri, 2–3 dakika
    python3 odunlesim_siniri.py     # ödünleşim sınırı, birkaç saniye

Ayrıntılar `kod/BENIOKU.md` dosyasındadır.

## Lisans

Kod MIT lisansıyla, kart şablonu, STL dosyaları, veri setleri ve video CC BY 4.0 lisansıyla paylaşılmaktadır (bk. `LICENSE`). Kullanırken projeye kaynak göstermeniz yeterlidir.

## Kaynaklar

Ruangwises, S. (2023). An improved physical ZKP for Nonogram and Nonogram Color. *Journal of Combinatorial Optimization, 45*(5), Makale 122. https://doi.org/10.1007/s10878-023-01050-5

Ergüder, A. A. (2011). Şenkaya Yöresi'nde Bardız, Goşken ve Şabani dokumaları. *Arış, 6*, 40–59.

Site, video ve kodun bir bölümü yapay zekâ desteğiyle hazırlanmış, proje ekibince kontrol edilmiştir.
