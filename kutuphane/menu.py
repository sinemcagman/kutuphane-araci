"""Menu katmani: kullanicidan secim alip ilgili islemi yapan dongu."""
from datetime import date
from pathlib import Path

from kutuphane import rapor
from kutuphane.veri import KutuphaneVerisi

MENU = """
===== KUTUPHANE =====
1) Geciken kitaplari listele
2) Uye cezasi sorgula
3) Atlanan (bozuk) satirlari goster
4) JSON rapor yaz
0) Cikis"""


def menu_calistir(veri: KutuphaneVerisi, bugun: date) -> None:
    """Sec -> islem -> tekrar. 0 girilene kadar doner."""
    while True:
        print(MENU)
        try:
            secim = input("Seciminiz: ").strip()
        except (EOFError, KeyboardInterrupt):
            # Ctrl+C / Ctrl+Z ile cikinca program cokmesin
            print("\nCikiliyor.")
            break

        if secim == "1":
            print(rapor.gecikenler_metni(veri, bugun))
        elif secim == "2":
            uye_id = input("Uye numarasi (orn. U01): ")
            print(rapor.uye_ceza_metni(veri, uye_id, bugun))
        elif secim == "3":
            print(rapor.atlanan_metni(veri))
        elif secim == "4":
            ad = input("Dosya adi [rapor.json]: ").strip() or "rapor.json"
            try:
                rapor.json_yaz(Path(ad), rapor.rapor_sozlugu(veri, bugun))
            except OSError as hata:
                print(f"Dosya yazilamadi: {hata}")
            else:
                print(f"{ad} yazildi.")
        elif secim == "0":
            print("Gule gule!")
            break
        else:
            print("Gecersiz secim, 0-4 arasi bir sayi girin.")
