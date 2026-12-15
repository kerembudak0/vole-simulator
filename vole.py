# vole.py - Vole simulator proje Komut Satiri ve Cikti Yonetimi
import sys
from memory import Memory
from cpu import CPU
from float8 import FloatOverflow


def parse_arguments():
    path = None
    trace = False
    start = 0x00
    max_steps = 1000

    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == "-h" or arg == "--help":
            print("Usage: python vole.py <program.txt> [--trace] [--start XY] [--max-steps N]")
            sys.exit(0)
        elif arg == "--trace":
            trace = True
            i += 1
        elif arg == "--start":
            if i + 1 >= len(sys.argv):
                print("Error: --start needs an address")
                sys.exit(1)
            try:
                start = int(sys.argv[i + 1], 16)
            except ValueError:
                print("Error: Invalid hex for --start")
                sys.exit(1)
            if start < 0 or start > 255:
                print("Error: --start out of range")
                sys.exit(1)
            i += 2
        elif arg == "--max-steps":
            if i + 1 >= len(sys.argv):
                print("Error: --max-steps needs a number")
                sys.exit(1)
            try:
                max_steps = int(sys.argv[i + 1])
            except ValueError:
                print("Error: Invalid number for --max-steps")
                sys.exit(1)
            if max_steps <= 0:
                print("Error: --max-steps must be > 0")
                sys.exit(1)
            i += 2
        elif arg[0] == "-":
            print("Error: Unknown option", arg)
            sys.exit(1)
        else:
            if path != None:
                print("Error: Too many files")
                sys.exit(1)
            path = arg
            i += 1

    if path == None:
        print("Usage: python vole.py <program.txt> [--trace] [--start XY] [--max-steps N]")
        sys.exit(1)

    return path, trace, start, max_steps


def print_final_state(reason, pc, steps, registers, memory):
    print("=== FINAL STATE ===")
    print(f"Reason: {reason}")
    print(f"PC: {pc:02X}")
    print(f"Steps: {steps}")

    print("Registers:")
    for i in range(16):
        print(f"R{i:X}: {registers[i]:02X}", end="  ")
        if (i + 1) % 4 == 0:
            print()

    print("Changed Memory:")
    changed = 0
    for addr in range(256):
        val = memory.read(addr)
        if val != memory.initial_cells[addr]:
            print(f"  {addr:02X}: {val:02X} (was {memory.initial_cells[addr]:02X})")
            changed = 1
    if changed == 0:
        print("  (none)")


def main():
    path, trace, start, max_steps = parse_arguments()

    mem = Memory()
    try:
        mem.load_program(path)
        mem.save_snapshot()
    except (FileNotFoundError, ValueError) as err:
        print(err)
        sys.exit(1)

    cpu = CPU(mem)
    cpu.pc = start
    cpu.max_steps = max_steps

    reason = "HALTED"
    try:
        while not cpu.halted:
            pc_now = cpu.pc
            try:
                cpu.step()
            except (RuntimeError, ValueError, FloatOverflow) as err:
                if str(err) != "":
                    reason = str(err)
                else:
                    reason = "FLOAT OVERFLOW"
                break

            if trace:
                regs = ""
                for i in range(16):
                    regs += f"R{i:X}={cpu.registers[i]:02X} "
                print(f"[Step {cpu.step_count}] PC={pc_now:02X} IR={cpu.ir:04X} ({cpu.last_disasm}) | {regs.strip()}")
    except KeyboardInterrupt:
        reason = "INTERRUPTED"

    print_final_state(reason, cpu.pc, cpu.step_count, cpu.registers, mem)


if __name__ == "__main__":
    main()