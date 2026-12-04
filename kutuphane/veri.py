"""Veri katmani: CSV dosyalarini okur, bozuk satirlari atlar ve kaydini tutar."""
import csv
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from kutuphane.model import Kitap, Odunc, Uye

TARIH_BICIMLERI = ("%d.%m.%Y", "%Y-%m-%d")
AYRAC = ";"

UYE_ALANLARI = ("uye_id", "ad")
KITAP_ALANLARI = ("kitap_id", "ad", "yazar")
ODUNC_ALANLARI = ("uye_id", "kitap_id", "alis_tarihi", "iade_tarihi")


class VeriHatasi(Exception):
    """Dosya hic kullanilamiyor: yok, bos ya da basligi yanlis."""


@dataclass
class SatirHatasi:
    """Atlanan bir satir: hangi dosya, kacinci satir ve neden."""

    dosya: str
    satir_no: int
    sebep: str


@dataclass
class KutuphaneVerisi:
    """Uc dosyadan okunan her sey bir arada."""

    uyeler: dict[str, Uye] = field(default_factory=dict)
    kitaplar: dict[str, Kitap] = field(default_factory=dict)
    oduncler: list[Odunc] = field(default_factory=list)
    atlananlar: list[SatirHatasi] = field(default_factory=list)


def tarihe_cevir(metin: str) -> date:
    """'01.11.2026' ya da '2026-11-01' bicimindeki metni date'e cevirir."""
    ham = metin.strip()
    for bicim in TARIH_BICIMLERI:
        try:
            return datetime.strptime(ham, bicim).date()
        except ValueError:
            continue
    raise ValueError(f"tarih anlasilamadi: {ham!r}")


def satirlari_oku(yol: Path, alanlar: tuple[str, ...]) -> Iterator[tuple[int, dict[str, str]]]:
    """Dosyayi satir satir verir (satir_no, satir). Dosya yoksa/baslik yanlissa VeriHatasi."""
    try:
        with open(yol, encoding="utf-8-sig", newline="") as dosya:
            okuyucu = csv.DictReader(dosya, delimiter=AYRAC)
            if okuyucu.fieldnames is None:
                raise VeriHatasi(f"dosya bos: {yol.name}")
            basliklar = [b.strip().lower() for b in okuyucu.fieldnames]
            eksik = [a for a in alanlar if a not in basliklar]
            if eksik:
                raise VeriHatasi(f"{yol.name} basligi yanlis, eksik sutun: {', '.join(eksik)}")
            okuyucu.fieldnames = basliklar
            # 1. satir baslik oldugu icin veri 2'den baslar
            for no, satir in enumerate(okuyucu, start=2):
                yield no, satir
    except FileNotFoundError as hata:
        raise VeriHatasi(f"dosya bulunamadi: {yol}") from hata


def _alan(satir: dict[str, str], ad: str) -> str:
    """Satirdan alani bosluklari kirpilmis olarak alir (None gelirse bos metin)."""
    return (satir.get(ad) or "").strip()


def uyeleri_oku(yol: Path, atlananlar: list[SatirHatasi]) -> dict[str, Uye]:
    """uyeler.csv -> {uye_id: Uye}. Bozuk satirlar atlananlar listesine eklenir."""
    uyeler: dict[str, Uye] = {}
    for no, satir in satirlari_oku(yol, UYE_ALANLARI):
        try:
            uye = Uye(_alan(satir, "uye_id"), _alan(satir, "ad"))
        except ValueError as hata:
            atlananlar.append(SatirHatasi(yol.name, no, str(hata)))
            continue
        uyeler[uye.uye_id] = uye
    return uyeler


def kitaplari_oku(yol: Path, atlananlar: list[SatirHatasi]) -> dict[str, Kitap]:
    """kitaplar.csv -> {kitap_id: Kitap}. Bozuk satirlar atlanir."""
    kitaplar: dict[str, Kitap] = {}
    for no, satir in satirlari_oku(yol, KITAP_ALANLARI):
        try:
            kitap = Kitap(_alan(satir, "kitap_id"), _alan(satir, "ad"), _alan(satir, "yazar"))
        except ValueError as hata:
            atlananlar.append(SatirHatasi(yol.name, no, str(hata)))
            continue
        kitaplar[kitap.kitap_id] = kitap
    return kitaplar


def odunc_satiri_cevir(satir: dict[str, str]) -> Odunc:
    """Ham odunc satirini Odunc nesnesine cevirir; bozuksa ValueError."""
    iade_metni = _alan(satir, "iade_tarihi")
    iade = tarihe_cevir(iade_metni) if iade_metni else None
    return Odunc(
        uye_id=_alan(satir, "uye_id"),
        kitap_id=_alan(satir, "kitap_id"),
        alis_tarihi=tarihe_cevir(_alan(satir, "alis_tarihi")),
        iade_tarihi=iade,
    )


def odunclari_oku(yol: Path, uyeler: dict[str, Uye], kitaplar: dict[str, Kitap],
                  atlananlar: list[SatirHatasi]) -> list[Odunc]:
    """odunc.csv'yi okur. Bilinmeyen uye/kitap iceren satir da bozuk sayilir."""
    oduncler: list[Odunc] = []
    for no, satir in satirlari_oku(yol, ODUNC_ALANLARI):
        try:
            odunc = odunc_satiri_cevir(satir)
            if odunc.uye_id not in uyeler:
                raise ValueError(f"boyle bir uye yok: {odunc.uye_id}")
            if odunc.kitap_id not in kitaplar:
                raise ValueError(f"boyle bir kitap yok: {odunc.kitap_id}")
        except ValueError as hata:
            atlananlar.append(SatirHatasi(yol.name, no, str(hata)))
            continue
        oduncler.append(odunc)
    return oduncler


def hepsini_oku(klasor: Path) -> KutuphaneVerisi:
    """data klasorundeki uc dosyayi sirayla okur."""
    veri = KutuphaneVerisi()
    veri.uyeler = uyeleri_oku(klasor / "uyeler.csv", veri.atlananlar)
    veri.kitaplar = kitaplari_oku(klasor / "kitaplar.csv", veri.atlananlar)
    veri.oduncler = odunclari_oku(klasor / "odunc.csv", veri.uyeler, veri.kitaplar,
                                  veri.atlananlar)
    return veri
