# float8.py - 8 bitlik kayan nokta
def decode_float(bayt: int) -> tuple[int, int, int]:
    """8 bitlik (0-255) sayıyı (isaret, us, mantis) alanlarına ayırır."""
    bayt &= 0xFF
    isaret = (bayt >> 7) & 0b1
    us = (bayt >> 4) & 0b111
    mantis = bayt & 0b1111
    return isaret, us, mantis
  class FloatOverflow(Exception):
    """Sonucun üssü 3'ü aşarsa fırlatılır (FLOAT OVERFLOW)."""


def float_degeri(bayt: int) -> float:
    """Baytın ondalık değeri. Yalnızca F komutu X=3 çıktısı için kullanılır."""
    isaret, us, mantis = decode_float(bayt)
    deger = (mantis / 16) * 2 ** (us - 4)
    return -deger if isaret else deger


def float_topla(a: int, b: int) -> int:
    """İki 8 bitlik kayan noktalı sayıyı toplar, 8 bitlik sonuç döndürür.

    Yalnızca tam sayı ve bit işlemleri kullanır. Sonuç kesilir, yuvarlanmaz.
    """
    sa, ua, ma = decode_float(a)
    sb, ub, mb = decode_float(b)

    # Mantisi 0 olan sayı sıfırdır, üssü önemli değil.
    if ma == 0 and mb == 0:
        return 0

    # Gerçek üsler (fazlalık-4'ü çıkar). Sıfır olanı en küçük üs hesabına katma.
    ea, eb = ua - 4, ub - 4
    ustler = []
    if ma:
        ustler.append(ea)
    if mb:
        ustler.append(eb)
    emin = min(ustler)

    # İkisini de en küçük üse hizala: mantisi sola kaydır, böylece hiç bit kaybolmaz.
    na = (ma << (ea - emin)) if ma else 0
    nb = (mb << (eb - emin)) if mb else 0
    if sa:
        na = -na
    if sb:
        nb = -nb

    toplam = na + nb
    if toplam == 0:
        return 0

    isaret = 1 if toplam < 0 else 0
    mutlak = abs(toplam)

    # Normalleştir: en soldaki 1 bit mantisin ilk biti olsun, 4 bitte kes.
    uzunluk = mutlak.bit_length()
    if uzunluk >= 4:
        yeni_mantis = mutlak >> (uzunluk - 4)   # fazla bitler kesilir
    else:
        yeni_mantis = mutlak << (4 - uzunluk)
    yeni_us = uzunluk + emin                     # gerçek üs

    if yeni_us > 3:
        raise FloatOverflow("FLOAT OVERFLOW")
    if yeni_us < -4:
        return 0

    return (isaret << 7) | ((yeni_us + 4) << 4) | yeni_mantis
