"""Komut satiri girisi:  python -m kutuphane [--gecikenler | --ceza U01 | --json rapor.json]"""
import argparse
import sys
from datetime import date
from pathlib import Path

from kutuphane import rapor
from kutuphane.cekirdek import tarihe_gore_suz
from kutuphane.menu import menu_calistir
from kutuphane.veri import VeriHatasi, hepsini_oku, tarihe_cevir

VARSAYILAN_VERI = Path(__file__).resolve().parent.parent / "data"


def tarih_argumani(metin: str) -> date:
    """--bugun icin: tarih anlasilmazsa argparse duzgun bir hata mesaji gostersin."""
    try:
        return tarihe_cevir(metin)
    except ValueError as hata:
        raise argparse.ArgumentTypeError(str(hata)) from hata


def arguman_ayristirici() -> argparse.ArgumentParser:
    """Programin kabul ettigi komutlari tanimlar."""
    ap = argparse.ArgumentParser(prog="kutuphane", description="Kutuphane yonetim araci")
    ap.add_argument("--gecikenler", action="store_true", help="geciken kitaplari listele")
    ap.add_argument("--ceza", metavar="UYE_ID", help="bir uyenin toplam cezasini goster")
    ap.add_argument("--json", metavar="DOSYA", help="raporu JSON dosyasina yaz")
    ap.add_argument("--bugun", type=tarih_argumani, metavar="TARIH",
                    help="hesabi bu tarihe gore yap, orn. 20.11.2026 (varsayilan: bugun)")
    ap.add_argument("--veri", default=str(VARSAYILAN_VERI),
                    help="CSV dosyalarinin klasoru (varsayilan: %(default)s)")
    return ap


def main(argv: list[str] | None = None) -> int:
    """Argumanlara gore islem yapar; hic arguman yoksa menuyu acar. Cikis kodu dondurur."""
    args = arguman_ayristirici().parse_args(argv)
    bugun = args.bugun or date.today()

    try:
        veri = hepsini_oku(Path(args.veri))
    except VeriHatasi as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1
    veri.oduncler = tarihe_gore_suz(veri.oduncler, bugun)

    if veri.atlananlar:
        print(f"Not: {len(veri.atlananlar)} bozuk satir atlandi.")

    komut_verildi = False
    if args.gecikenler:
        print(rapor.gecikenler_metni(veri, bugun))
        komut_verildi = True
    if args.ceza:
        print(rapor.uye_ceza_metni(veri, args.ceza, bugun))
        komut_verildi = True
    if args.json:
        try:
            rapor.json_yaz(Path(args.json), rapor.rapor_sozlugu(veri, bugun))
        except OSError as hata:
            print(f"HATA: {args.json} yazilamadi: {hata}", file=sys.stderr)
            return 1
        print(f"{args.json} yazildi.")
        komut_verildi = True

    if not komut_verildi:
        menu_calistir(veri, bugun)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
