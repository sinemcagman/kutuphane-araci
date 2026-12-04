"""Rapor katmani: hesaplanan sonuclari metne ve JSON dosyasina cevirir."""
import json
import os
from datetime import date
from decimal import Decimal
from pathlib import Path

from kutuphane.cekirdek import gecikenler, gecikme_gunu, odunc_cezasi, uye_toplam_ceza
from kutuphane.veri import KutuphaneVerisi


def uye_ceza_metni(veri: KutuphaneVerisi, uye_id: str, bugun: date) -> str:
    """Tek bir uyenin toplam cezasini yazi olarak dondurur."""
    uye_id = uye_id.strip().upper()
    if uye_id not in veri.uyeler:
        return f"'{uye_id}' numarali uye bulunamadi."
    toplam = uye_toplam_ceza(veri.oduncler, uye_id, bugun)
    return f"{veri.uyeler[uye_id]} -> toplam ceza: {toplam} TL"


def geciken_satirlari(veri: KutuphaneVerisi, bugun: date) -> list[dict]:
    """Geciken her odunc icin uye, kitap, gun ve ceza bilgisini sozluk olarak hazirlar."""
    satirlar = []
    for o in gecikenler(veri.oduncler, bugun):
        satirlar.append({
            "uye_id": o.uye_id,
            "uye": veri.uyeler[o.uye_id].ad,
            "kitap": veri.kitaplar[o.kitap_id].ad,
            "alis_tarihi": o.alis_tarihi.isoformat(),
            "gecikme_gunu": gecikme_gunu(o.alis_tarihi, bugun),
            "ceza": odunc_cezasi(o, bugun),
        })
    return satirlar


def gecikenler_metni(veri: KutuphaneVerisi, bugun: date) -> str:
    """Geciken kitaplari tablo gibi duz metin olarak dondurur."""
    satirlar = geciken_satirlari(veri, bugun)
    if not satirlar:
        return f"{bugun:%d.%m.%Y} itibariyla geciken kitap yok."
    metin = [f"Geciken kitaplar ({bugun:%d.%m.%Y})", "-" * 66]
    for s in satirlar:
        metin.append(f"{s['uye_id']:<4} {s['uye']:<15} {s['kitap']:<28} "
                     f"{s['gecikme_gunu']:>3} gun {s['ceza']:>7} TL")
    metin.append("-" * 66)
    toplam = sum((s["ceza"] for s in satirlar), Decimal("0.00"))
    metin.append(f"Toplam {len(satirlar)} kayit, toplam ceza {toplam} TL")
    return "\n".join(metin)


def atlanan_metni(veri: KutuphaneVerisi) -> str:
    """Okurken atlanan bozuk satirlarin listesi."""
    if not veri.atlananlar:
        return "Atlanan satir yok."
    metin = [f"{len(veri.atlananlar)} bozuk satir atlandi:"]
    for a in veri.atlananlar:
        metin.append(f"  {a.dosya} satir {a.satir_no}: {a.sebep}")
    return "\n".join(metin)


def rapor_sozlugu(veri: KutuphaneVerisi, bugun: date) -> dict:
    """JSON'a yazilacak rapor. Para degerleri metin olarak tutulur ('47.50')."""
    gecikler = geciken_satirlari(veri, bugun)
    toplam = sum((s["ceza"] for s in gecikler), Decimal("0.00"))
    for s in gecikler:
        s["ceza"] = str(s["ceza"])
    return {
        "tarih": bugun.isoformat(),
        "uye_sayisi": len(veri.uyeler),
        "kitap_sayisi": len(veri.kitaplar),
        "odunc_sayisi": len(veri.oduncler),
        "atlanan_satir": len(veri.atlananlar),
        "gecikenler": gecikler,
        "toplam_ceza": str(toplam),
        "atlananlar": [
            {"dosya": a.dosya, "satir_no": a.satir_no, "sebep": a.sebep}
            for a in veri.atlananlar
        ],
    }


def json_yaz(yol: Path, rapor: dict) -> None:
    """Raporu once .tmp dosyasina yazar, sonra os.replace ile yerine koyar (yarim dosya kalmaz)."""
    gecici = yol.with_suffix(yol.suffix + ".tmp")
    gecici.write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(gecici, yol)
