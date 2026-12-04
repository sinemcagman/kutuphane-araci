"""Cekirdek fonksiyonlarin testleri (gecikme ve ceza)."""
from datetime import date
from decimal import Decimal

import pytest

from kutuphane.cekirdek import (
    ceza_hesapla,
    gecikenler,
    gecikme_gunu,
    tarihe_gore_suz,
    uye_toplam_ceza,
)
from kutuphane.model import Odunc

BUGUN = date(2026, 12, 4)


@pytest.mark.parametrize(
    "alis, beklenen",
    [
        (date(2026, 12, 4), 0),     # bugun aldi
        (date(2026, 11, 20), 0),    # tam 14 gun -> gecikme yok
        (date(2026, 11, 19), 1),    # 15 gun -> 1 gun gecikme
        (date(2026, 11, 1), 19),    # 33 gun -> 19 gun
    ],
)
def test_gecikme_gunu(alis, beklenen):
    assert gecikme_gunu(alis, BUGUN) == beklenen


def test_gecikme_gelecek_tarih_hata_verir():
    with pytest.raises(ValueError):
        gecikme_gunu(date(2026, 12, 10), BUGUN)


@pytest.mark.parametrize(
    "gun, beklenen",
    [(0, Decimal("0.00")), (1, Decimal("2.50")), (6, Decimal("15.00")), (19, Decimal("47.50"))],
)
def test_ceza_hesapla(gun, beklenen):
    sonuc = ceza_hesapla(gun)
    assert sonuc == beklenen
    assert isinstance(sonuc, Decimal)


def test_negatif_gecikme_cezasi_hata_verir():
    with pytest.raises(ValueError):
        ceza_hesapla(-3)


def test_iade_edilen_kitap_gecikenlerde_yok():
    oduncler = [
        Odunc("U01", "K01", date(2026, 11, 1)),                       # hala uyede, gecikmis
        Odunc("U02", "K02", date(2026, 11, 1), date(2026, 11, 10)),   # iade edilmis
        Odunc("U03", "K03", date(2026, 12, 1)),                       # yeni almis
    ]
    sonuc = gecikenler(oduncler, BUGUN)
    assert [o.uye_id for o in sonuc] == ["U01"]


def test_uye_toplam_ceza():
    oduncler = [
        Odunc("U01", "K01", date(2026, 11, 1)),                       # 19 gun -> 47.50
        Odunc("U01", "K02", date(2026, 11, 1), date(2026, 11, 20)),   # 19 gun tutmus -> 5 gun -> 12.50
        Odunc("U02", "K03", date(2026, 11, 1)),
    ]
    assert uye_toplam_ceza(oduncler, "U01", BUGUN) == Decimal("60.00")
    assert uye_toplam_ceza(oduncler, "U99", BUGUN) == Decimal("0.00")


def test_tarihe_gore_suz():
    oduncler = [
        Odunc("U01", "K01", date(2026, 11, 1)),
        Odunc("U02", "K02", date(2026, 11, 1), date(2026, 11, 25)),   # 20.11'de henuz iade edilmemis
        Odunc("U03", "K03", date(2026, 11, 22)),                      # 20.11'de daha alinmamis
    ]
    sonuc = tarihe_gore_suz(oduncler, date(2026, 11, 20))
    assert [o.uye_id for o in sonuc] == ["U01", "U02"]
    assert sonuc[1].iade_edildi is False
    assert len(gecikenler(sonuc, date(2026, 11, 20))) == 2
