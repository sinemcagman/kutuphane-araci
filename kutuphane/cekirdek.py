"""Cekirdek katman: gecikme ve ceza hesabi. Saf fonksiyonlar, dosya/ekran islemi yok."""
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from kutuphane.model import Odunc

GUN_LIMITI = 14                    # ilk 14 gun ucretsiz
GUNLUK_CEZA = Decimal("2.50")      # limitten sonra her gun 2,50 TL
KURUS = Decimal("0.01")


def gecikme_gunu(alis_tarihi: date, bugun: date, limit: int = GUN_LIMITI) -> int:
    """gecikme = max(0, (bugun - alis) - limit). Alis tarihi ileride ise ValueError."""
    if alis_tarihi > bugun:
        raise ValueError(f"alis tarihi bugunden sonra olamaz: {alis_tarihi}")
    gecen_gun = (bugun - alis_tarihi).days
    return max(0, gecen_gun - limit)


def ceza_hesapla(gecikme: int) -> Decimal:
    """Gecikme gununu TL cezaya cevirir. Sonuc Decimal ve 2 ondalikli."""
    if gecikme < 0:
        raise ValueError(f"gecikme negatif olamaz: {gecikme}")
    ceza = gecikme * GUNLUK_CEZA
    return ceza.quantize(KURUS, rounding=ROUND_HALF_UP)


def odunc_cezasi(odunc: Odunc, bugun: date) -> Decimal:
    """Tek bir odunc kaydinin cezasi."""
    gun = gecikme_gunu(odunc.alis_tarihi, odunc.son_gun(bugun))
    return ceza_hesapla(gun)


def gecikenler(oduncler: list[Odunc], bugun: date) -> list[Odunc]:
    """Hala uyede olan ve suresi gecmis odunc kayitlarini dondurur."""
    sonuc = []
    for o in oduncler:
        if o.iade_edildi:
            continue
        if gecikme_gunu(o.alis_tarihi, bugun) > 0:
            sonuc.append(o)
    return sonuc


def tarihe_gore_suz(oduncler: list[Odunc], bugun: date) -> list[Odunc]:
    """Verilen gunu 'bugun' kabul eder: o gunden sonra alinanlari atar,
    o gunden sonra iade edilenleri o gun icin hala uyede sayar."""
    sonuc = []
    for o in oduncler:
        if o.alis_tarihi > bugun:
            continue
        if o.iade_tarihi is not None and o.iade_tarihi > bugun:
            o = Odunc(o.uye_id, o.kitap_id, o.alis_tarihi)
        sonuc.append(o)
    return sonuc


def uye_toplam_ceza(oduncler: list[Odunc], uye_id: str, bugun: date) -> Decimal:
    """Bir uyenin butun odunc kayitlarindan gelen toplam ceza."""
    toplam = Decimal("0.00")
    for o in oduncler:
        if o.uye_id == uye_id:
            toplam += odunc_cezasi(o, bugun)
    return toplam
