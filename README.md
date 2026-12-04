# Kütüphane Yönetim Aracı

Python 9. hafta lab projesi. Üye, kitap ve ödünç kayıtlarını CSV dosyalarından okuyan,
geciken kitapları ve ceza tutarını (TL) hesaplayan, menüden ya da komut satırından
kullanılabilen ve rapor (metin + JSON) üreten bir konsol uygulaması.

## Çalıştırma

Python 3.10 veya üstü yeterli, dış kütüphane yok (testler için sadece `pytest`).

```
python -m kutuphane --gecikenler            # geciken kitaplar ve cezalari
python -m kutuphane --ceza U01              # bir uyenin toplam cezasi
python -m kutuphane --json rapor.json       # raporu JSON'a yaz
python -m kutuphane --gecikenler --bugun 20.11.2026   # (ek ozellik) baska bir gune gore
python -m kutuphane                         # menulu mod
python -m pytest -q                         # testler
```

Örnek çıktı (`--gecikenler --bugun 04.12.2026`):

```
Not: 8 bozuk satir atlandi.
Geciken kitaplar (04.12.2026)
------------------------------------------------------------------
U01  Ayse Yilmaz     Kurk Mantolu Madonna          19 gun   47.50 TL
U02  Mehmet Kaya     Tutunamayanlar                15 gun   37.50 TL
U04  Ali Celik       Yabanci                        8 gun   20.00 TL
U05  Elif Sahin      Ince Memed                     2 gun    5.00 TL
U08  Selin Arslan    Korluk                        12 gun   30.00 TL
------------------------------------------------------------------
Toplam 5 kayit, toplam ceza 140.00 TL
```

## Klasör yapısı

```
kutuphane-araci/
├── data/                  uyeler.csv, kitaplar.csv, odunc.csv  (; ayracli, bilerek bozuk satirli)
├── kutuphane/
│   ├── __main__.py        argparse ile komut satiri (python -m kutuphane)
│   ├── model.py           Uye, Kitap, Odunc siniflari
│   ├── cekirdek.py        gecikme ve ceza hesabi (saf fonksiyonlar)
│   ├── veri.py            CSV okuma, bozuk satiri atlama
│   ├── rapor.py           metin rapor ve JSON'a yazma
│   └── menu.py            menulu dongu
└── tests/                 test_cekirdek.py, test_veri.py
```

Katmanlar tek yönlü: `model` hiçbir şeyi import etmiyor, `cekirdek` sadece `model`'i,
`veri` sadece `model`'i, `rapor` `cekirdek` ve `veri`'yi, `menu` `rapor`'u kullanıyor.
Böylece döngüsel import (4. hafta) olmuyor.

## Ceza kuralı

```
gecikme gunu = max(0, (bugun - alis gunu) - 14)
ceza         = gecikme gunu * 2.50 TL     (Decimal, 2 ondalik)
```

Kitap iade edilmişse "bugün" yerine iade tarihi kullanılıyor. Yani geç getirilen
kitabın cezası da üyenin toplam cezasına ekleniyor ama artık "geciken" listesinde çıkmıyor.

## Sekiz haftanın projedeki karşılığı

| Hafta | Konu | Projede nerede |
|---|---|---|
| 1–2 | koşul, döngü, girdi | `menu.py` → `while True` + `input` + `if/elif` ile seç → işlem → tekrar |
| 3 | sınıflar | `model.py` → `Uye`, `Kitap`, `Odunc` (`@dataclass`, `__post_init__`, `__str__`, `@property iade_edildi`, `son_gun()`) |
| 4 | modüller | `kutuphane/` paketi, 5 katman + `__main__.py` |
| 5 | dosya / istisna / CLI | `veri.py` CSV okuma (`with open`, `utf-8-sig`), `VeriHatasi`, `__main__.py` argparse |
| 6 | kalite | tüm fonksiyonlarda tip ipucu + docstring, 22 pytest testi |
| 7 | proje / Git | bu repo, `.gitignore`, adım adım commit geçmişi |
| 8 | veri katmanı | bozuk satır atlanıp sayılıyor, ceza `Decimal`, rapor JSON'a atomik yazılıyor |

## Tasarım günlüğü

- **Neden üç ayrı CSV?** Ödünç kaydında sadece `uye_id` ve `kitap_id` var, isimler ayrı
  dosyalarda. Böylece bir üyenin adı değişse tek satırı değiştirmek yetiyor. Okurken
  önce üyeleri ve kitapları sözlüğe (`{id: nesne}`) koyuyorum, ödünç satırında bilinmeyen
  bir id varsa o satırı bozuk sayıyorum (`U99`, `K99` satırları bu yüzden atlanıyor).
- **Bozuk satırlar:** 8. haftadaki gibi hatayı yutmuyorum; her bozuk satırı dosya adı,
  satır numarası ve sebebiyle `atlananlar` listesine ekliyorum. Satır numarası 2'den
  başlıyor çünkü 1. satır başlık; böylece Excel'de aynı satırı bulabiliyorum.
  Program açılınca kaç satır atlandığını yazıyor, menüde 3 ile hepsini görebiliyorsun.
- **Dosya yok / başlık yanlış:** Bunlar satır hatası değil, dosyanın tamamı kullanılamaz.
  O yüzden ayrı bir istisna (`VeriHatasi`) fırlatıyorum, `__main__` bunu yakalayıp
  `HATA: ...` yazıyor ve çıkış kodu 1 dönüyor; program traceback ile çökmüyor.
- **Saf fonksiyonlar:** `gecikme_gunu` ve `ceza_hesapla` tarih ve sayı alıp sonuç döndürüyor,
  ne dosya okuyor ne ekrana yazıyor. Bu yüzden test etmesi çok kolay oldu. "Bugün"ü de
  fonksiyonun içinde `date.today()` ile almak yerine parametre yaptım, yoksa testler her gün
  farklı sonuç verirdi.
- **Para:** Ceza her yerde `Decimal("2.50")` ile hesaplanıyor ve `quantize` ile 2 haneye
  yuvarlanıyor. JSON `Decimal`'i bilmediği için rapora `"47.50"` gibi metin olarak yazıyorum.
- **Atomik yazma:** `json_yaz` önce `rapor.json.tmp`'ye yazıyor sonra `os.replace` ile
  yerine koyuyor; yazarken program kesilse bile yarım rapor kalmıyor.
- **Menüden çıkış:** İlk hâlinde Ctrl+C'ye basınca traceback çıkıyordu, `EOFError` ve
  `KeyboardInterrupt` yakalayıp düzgün çıkış yaptım.

## Serbest ek: `--bugun` (tarihe göre süzme)

`--bugun 20.11.2026` verince program o günü "bugün" kabul ediyor: o tarihten sonra alınan
kitapları hesaba katmıyor, o tarihten sonra iade edilenleri o gün hâlâ üyedeymiş gibi sayıyor.
Geçmiş bir gündeki durumu görmek ve örnek veriyle hep aynı sonucu almak için ekledim
(`cekirdek.tarihe_gore_suz`, testi `test_tarihe_gore_suz`).

## Testler

```
python -m pytest -q
```

- `test_cekirdek.py`: gecikme günü (parametrize, 14 gün sınırı dahil), ceza (parametrize,
  Decimal mi kontrolü), ileri tarihli alışta ve negatif gecikmede `raises(ValueError)`,
  geciken listesi, üye toplam cezası, `--bugun` süzmesi.
- `test_veri.py`: tarih çevirme (iki biçim + bozuk değerler), dosya yoksa ve başlık yanlışsa
  `raises(VeriHatasi)`, `tmp_path` ile bozuk satırların atlanıp sayılması.

## Yapay zekâ kullanımı

Projede yapay zekâdan (sohbet asistanı) yardım aldım. Nerelerde:

- Başta klasör yapısını ve katmanların birbirini nasıl import edeceğini sordum.
- `argparse` ile `--ceza U01` gibi değer alan bir seçenek nasıl yazılır, ona baktım.
- Test fikirleri istedim (14 gün sınırını ayrıca test etmek oradan geldi).
- Menüde Ctrl+C'de çökme sorununun sebebini (`EOFError`/`KeyboardInterrupt`) ona sordum.

**Değiştirdiğim / reddettiğim kararlar:**

1. YZ ilk önce ceza için `round(gun * 2.5, 2)` yani float kullanmayı önerdi. Bunu
   reddettim; 5. ve 8. haftada `round(2.675, 2)` sonucunun `2.67` çıktığını görmüştük,
   para float ile tutulmamalı. `Decimal("2.50")` ve `quantize` kullandım.
2. CSV'leri `pandas` ile okumayı önerdi. Kullanmadım: derste `csv` modülünü gördük,
   ayrıca bozuk satırın satır numarasını ve sebebini kendim tutmak istiyordum;
   pandas'ta bozuk satır ya hata verip duruyor ya da sessizce atlanıyor.
3. Gecikme fonksiyonunun içinde `date.today()` çağırmayı önerdi. Bunu değiştirip `bugun`'ü
   parametre yaptım, çünkü öyle olunca test yazılamıyordu (sonuç her gün değişiyor).

Kodun her satırını okuyup çalıştırarak kontrol ettim, açıklayabilirim.
