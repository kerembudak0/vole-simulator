# tests/run_tests.py - Kayan nokta test çalıştırıcı
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from float8 import FloatOverflow, float_topla


def parse_load_test(path: Path) -> tuple[int, int]:
    """00: 20XX ve 02: 21YY satırlarından iki 8-bit kayan nokta değerini okur."""
    vals = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        code_part = raw_line.split(";", 1)[0].strip()
        if not code_part or ":" not in code_part:
            continue
        _, val_str = [p.strip() for p in code_part.split(":", 1)]
        if len(val_str) == 4 and val_str[0].upper() == "2":
            reg = int(val_str[1], 16)
            imm = int(val_str[2:4], 16)
            vals[reg] = imm
    return vals[0], vals[1]


def main() -> None:
    tests_dir = Path(__file__).resolve().parent
    passed = 0
    total = 0

    # 1) test_float_truncation.txt: 0x6A + 0x28 -> 0x6A
    total += 1
    a, b = parse_load_test(tests_dir / "test_float_truncation.txt")
    res = float_topla(a, b)
    assert res == 0x6A, f"Truncation beklenenden farklı: {res:02X}"
    passed += 1

    # 2) test_float_overflow.txt: 0x78 + 0x78 -> FloatOverflow
    total += 1
    a, b = parse_load_test(tests_dir / "test_float_overflow.txt")
    try:
        res = float_topla(a, b)
        raise AssertionError(f"Overflow bekleniyordu, {res:02X} döndü")
    except FloatOverflow:
        passed += 1

    # 3) test_float_negative.txt: 0xDC + 0xC8 -> 0xE8
    total += 1
    a, b = parse_load_test(tests_dir / "test_float_negative.txt")
    res = float_topla(a, b)
    assert res == 0xE8, f"Negative beklenenden farklı: {res:02X}"
    passed += 1

    # 4) test_float_underflow.txt: 0x6A + 0xEA -> 0x00
    total += 1
    a, b = parse_load_test(tests_dir / "test_float_underflow.txt")
    res = float_topla(a, b)
    assert res == 0x00, f"Underflow/Zero beklenenden farklı: {res:02X}"
    passed += 1

    print(f"Başarılı test: {passed}/{total}")


if __name__ == "__main__":
    main()
