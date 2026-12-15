# tests/run_tests.py - Kayan nokta ve Vole simulator test calistirici
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from float8 import FloatOverflow, float_topla


def parse_load_test(path: Path) -> tuple[int, int]:
    """00: 20XX ve 02: 21YY satirlarindan iki 8-bit kayan nokta degerini okur."""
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


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / "vole.py"), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def main() -> None:
    tests_dir = Path(__file__).resolve().parent
    passed = 0
    total = 0

    # --- Float8 Birim Testleri ---
    # 1) test_float_truncation.txt: 0x6A + 0x28 -> 0x6A
    total += 1
    a, b = parse_load_test(tests_dir / "test_float_truncation.txt")
    res = float_topla(a, b)
    assert res == 0x6A, f"Truncation beklenenden farkli: {res:02X}"
    passed += 1

    # 2) test_float_overflow.txt: 0x7F + 0x7F -> FloatOverflow
    total += 1
    a, b = parse_load_test(tests_dir / "test_float_overflow.txt")
    try:
        res = float_topla(a, b)
        raise AssertionError(f"Overflow bekleniyordu, {res:02X} dondu")
    except FloatOverflow:
        passed += 1

    # 3) test_float_negative.txt: 0xDC + 0xC8 -> 0xE8
    total += 1
    a, b = parse_load_test(tests_dir / "test_float_negative.txt")
    res = float_topla(a, b)
    assert res == 0xE8, f"Negative beklenenden farkli: {res:02X}"
    passed += 1

    # 4) test_float_underflow.txt: 0x6A + 0xEA -> 0x00
    total += 1
    a, b = parse_load_test(tests_dir / "test_float_underflow.txt")
    res = float_topla(a, b)
    assert res == 0x00, f"Underflow/Zero beklenenden farkli: {res:02X}"
    passed += 1

    # --- CLI, Bellek ve Sinir Testleri ---
    # 5) test_fadd_normal.txt
    total += 1
    proc = run_cli("tests/test_fadd_normal.txt")
    assert proc.returncode == 0
    assert "Reason: HALTED" in proc.stdout and "R2: 4E" in proc.stdout
    assert "Changed Memory:\n  (none)" in proc.stdout
    passed += 1

    # 6) test_memory_write.txt
    total += 1
    proc = run_cli("tests/test_memory_write.txt")
    assert proc.returncode == 0
    assert "Reason: HALTED" in proc.stdout and "R1: 42" in proc.stdout
    assert "20: 42 (was 00)" in proc.stdout
    passed += 1

    # 7) test_start_address.txt (--start 10)
    total += 1
    proc = run_cli("tests/test_start_address.txt", "--start", "10")
    assert proc.returncode == 0
    assert "Reason: HALTED" in proc.stdout and "PC: 12" in proc.stdout and "Steps: 1" in proc.stdout
    passed += 1

    # 8) test_max_steps.txt (--max-steps 5)
    total += 1
    proc = run_cli("tests/test_max_steps.txt", "--max-steps", "5")
    assert "Reason: STEP LIMIT REACHED" in proc.stdout and "Steps: 5" in proc.stdout
    passed += 1

    # 9) test_invalid_syntax.txt
    total += 1
    proc = run_cli("tests/test_invalid_syntax.txt")
    assert proc.returncode == 1
    assert "Invalid format" in proc.stdout and "Invalid hex" in proc.stdout
    passed += 1

    # 10) test_out_of_range.txt
    total += 1
    proc = run_cli("tests/test_out_of_range.txt")
    assert proc.returncode == 1
    assert "Out of range" in proc.stdout
    passed += 1

    # 11) test_bitwise_logic_789.txt
    total += 1
    proc = run_cli("tests/test_bitwise_logic_789.txt")
    assert proc.returncode == 0
    assert "Reason: HALTED" in proc.stdout and "R3: FC" in proc.stdout and "R4: 30" in proc.stdout and "R5: CC" in proc.stdout
    passed += 1

    # 12) test_signed_add_5.txt
    total += 1
    proc = run_cli("tests/test_signed_add_5.txt")
    assert proc.returncode == 0
    assert "Reason: HALTED" in proc.stdout and "R3: 01" in proc.stdout
    passed += 1

    # 13) test_jump_equal_b.txt
    total += 1
    proc = run_cli("tests/test_jump_equal_b.txt")
    assert proc.returncode == 0
    assert "Reason: HALTED" in proc.stdout and "Steps: 3" in proc.stdout
    passed += 1

    print(f"Başarılı test: {passed}/{total}")


if __name__ == "__main__":
    main()
