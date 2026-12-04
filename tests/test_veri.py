"""Veri katmani testleri. Her test kendi gecici dosyasini tmp_path ile yazar."""
from datetime import date
from pathlib import Path

import pytest

from kutuphane.veri import VeriHatasi, hepsini_oku, tarihe_cevir, uyeleri_oku


def dosya_yaz(klasor: Path, ad: str, icerik: str) -> Path:
    """Test icin kucuk bir CSV yazar."""
    yol = klasor / ad
    yol.write_text(icerik, encoding="utf-8")
    return yol


@pytest.mark.parametrize("metin", ["01.11.2026", "2026-11-01", " 01.11.2026 "])
def test_tarihe_cevir(metin):
    assert tarihe_cevir(metin) == date(2026, 11, 1)


@pytest.mark.parametrize("metin", ["31.02.2026", "yarin", ""])
def test_tarihe_cevir_bozuk(metin):
    with pytest.raises(ValueError):
        tarihe_cevir(metin)


def test_dosya_yoksa_veri_hatasi(tmp_path):
    with pytest.raises(VeriHatasi):
        uyeleri_oku(tmp_path / "yok.csv", [])


def test_baslik_yanlissa_veri_hatasi(tmp_path):
    yol = dosya_yaz(tmp_path, "uyeler.csv", "numara;isim\nU01;Ayse\n")
    with pytest.raises(VeriHatasi, match="basligi yanlis"):
        uyeleri_oku(yol, [])


def test_bozuk_satirlar_atlanir(tmp_path):
    dosya_yaz(tmp_path, "uyeler.csv", "uye_id;ad\nU01;Ayse\nU02;\n")
    dosya_yaz(tmp_path, "kitaplar.csv", "kitap_id;ad;yazar\nK01;Korluk;Saramago\n")
    dosya_yaz(tmp_path, "odunc.csv",
              "uye_id;kitap_id;alis_tarihi;iade_tarihi\n"
              "U01;K01;01.11.2026;\n"
              "U01;K01;31.02.2026;\n"      # bozuk tarih
              "U05;K01;01.11.2026;\n")     # olmayan uye
    veri = hepsini_oku(tmp_path)
    assert len(veri.uyeler) == 1
    assert len(veri.oduncler) == 1
    assert len(veri.atlananlar) == 3
    assert [a.satir_no for a in veri.atlananlar] == [3, 3, 4]
