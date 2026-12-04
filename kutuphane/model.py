"""Model katmani: Uye, Kitap ve Odunc siniflari. Baska modul import etmez."""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Uye:
    """Kutuphane uyesi."""

    uye_id: str
    ad: str

    def __post_init__(self) -> None:
        if not self.uye_id.strip():
            raise ValueError("uye_id bos olamaz")
        if not self.ad.strip():
            raise ValueError(f"uye adi bos olamaz: {self.uye_id!r}")

    def __str__(self) -> str:
        return f"{self.uye_id} - {self.ad}"


@dataclass(frozen=True)
class Kitap:
    """Kutuphanedeki bir kitap."""

    kitap_id: str
    ad: str
    yazar: str

    def __post_init__(self) -> None:
        if not self.kitap_id.strip():
            raise ValueError("kitap_id bos olamaz")
        if not self.ad.strip():
            raise ValueError(f"kitap adi bos olamaz: {self.kitap_id!r}")

    def __str__(self) -> str:
        return f"{self.ad} ({self.yazar})"


@dataclass(frozen=True)
class Odunc:
    """Bir uyenin bir kitabi odunc almasi. iade_tarihi None ise kitap hala uyede."""

    uye_id: str
    kitap_id: str
    alis_tarihi: date
    iade_tarihi: date | None = None

    def __post_init__(self) -> None:
        if not self.uye_id.strip() or not self.kitap_id.strip():
            raise ValueError("uye_id ve kitap_id bos olamaz")
        if self.iade_tarihi is not None and self.iade_tarihi < self.alis_tarihi:
            raise ValueError(f"iade tarihi alis tarihinden once olamaz: {self.iade_tarihi}")

    @property
    def iade_edildi(self) -> bool:
        """Kitap geri getirildi mi?"""
        return self.iade_tarihi is not None

    def son_gun(self, bugun: date) -> date:
        """Gecikme hesabinda kullanilacak tarih: iade edildiyse iade gunu, yoksa bugun."""
        if self.iade_tarihi is not None:
            return self.iade_tarihi
        return bugun
