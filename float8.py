# float8.py - Brookshear 8-bit Kayan Nokta Modülü


class FloatOverflow(Exception):
    """Sonucun gerçek üssü 3'ü aştığında fırlatılır (FLOAT OVERFLOW)."""


def decode_float(bayt: int) -> tuple[int, int, int]:
    """8 bitlik tam sayıyı (isaret, excess4_us, mantis) bileşenlerine ayırır."""
    bayt &= 0xFF
    isaret = (bayt >> 7) & 0x01
    us = (bayt >> 4) & 0x07
    mantis = bayt & 0x0F
    return isaret, us, mantis


def encode_float(isaret: int, gercek_us: int, mantis: int) -> int:
    """İşaret, gerçek üs (-4..3) ve 4 bitlik mantisi 8 bitlik bayta kodlar."""
    if mantis == 0 or gercek_us < -4:
        return 0x00
    if gercek_us > 3:
        raise FloatOverflow("FLOAT OVERFLOW")

    excess4_us = (gercek_us + 4) & 0x07
    return ((isaret & 0x01) << 7) | (excess4_us << 4) | (mantis & 0x0F)


def float_degeri(bayt: int) -> float:
    """Baytın ondalık değerini döndürür.

    Teknik kısıt gereği yalnızca F komutu X=3 çıktısı için kullanılmalıdır.
    """
    bayt &= 0xFF
    if bayt == 0x00:
        return 0.0

    isaret, us, mantis = decode_float(bayt)
    if mantis == 0:
        return 0.0

    deger = (mantis / 16.0) * (2 ** (us - 4))
    return -deger if isaret else deger


def float_topla(a: int, b: int) -> int:
    """İki 8 bitlik kayan noktalı sayıyı (işlem kodu 6) bit işlemleriyle toplar.

    Sonuç normalleştirilir ve 4 bitte kesilir (yuvarlama yapılmaz).
    Üs > 3 ise FloatOverflow fırlatır; üs < -4 veya sonuç 0 ise 0x00 döndürür.
    """
    sa, ua, ma = decode_float(a)
    sb, ub, mb = decode_float(b)

    # Sıfır kontrolü (mantis 0 ise sayı 0 kabul edilir)
    if ma == 0 and mb == 0:
        return 0x00
    if ma == 0:
        return 0x00 if mb == 0 else (b & 0xFF)
    if mb == 0:
        return a & 0xFF

    # Gerçek üsler: excess-4 değerinden 4 çıkarılır (-4 ile +3 arası)
    ea = ua - 4
    eb = ub - 4

    # Ortak en küçük üsse hizala (hiçbir bit kaybolmadan sola kaydırma)
    emin = ea if ea < eb else eb
    na = ma << (ea - emin)
    nb = mb << (eb - emin)

    if sa:
        na = -na
    if sb:
        nb = -nb

    toplam = na + nb
    if toplam == 0:
        return 0x00

    isaret = 1 if toplam < 0 else 0
    mutlak = -toplam if toplam < 0 else toplam

    # Normalleştirme: en soldaki '1' biti 4 bitlik mantisin en soluna getir
    uzunluk = mutlak.bit_length()
    if uzunluk >= 4:
        yeni_mantis = mutlak >> (uzunluk - 4)  # Fazla bitler budanır (kesilir)
    else:
        yeni_mantis = mutlak << (4 - uzunluk)

    # Yeni gerçek üs hesabı
    yeni_us = emin + uzunluk - 4

    return encode_float(isaret, yeni_us, yeni_mantis)
