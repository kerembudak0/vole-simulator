# memory.py - Vole simulator proje 256-bayt

class Memory:
    def __init__(self):
        self.cells = [0] * 256
        self.initial_cells = [0] * 256

    def reset(self):
        for i in range(256):
            self.cells[i] = 0
            self.initial_cells[i] = 0

    def read(self, address):
        return self.cells[address & 0xFF]

    def write(self, address, value):
        self.cells[address & 0xFF] = value & 0xFF

    def save_snapshot(self):
        self.initial_cells = self.cells.copy()

    def load_program(self, filepath):
        prog = []
        err = []
        i = 0

        with open(filepath, "r") as fp:
            for line in fp:
                i += 1
                line = line.split(";")[0].strip()
                if line == "":
                    continue

                parts = line.split(":")
                if len(parts) != 2:
                    err.append(f"Line {i}: Invalid format")
                    continue

                addr_str = parts[0].strip()
                val_str = parts[1].strip()

                try:
                    addr = int(addr_str, 16)
                    val = int(val_str, 16)
                except ValueError:
                    err.append(f"Line {i}: Invalid hex")
                    continue

                if addr < 0 or addr > 255 or val < 0:
                    err.append(f"Line {i}: Out of range")
                    continue

                if len(val_str) <= 2 and val <= 0xFF:
                    prog.append((addr, val))
                elif len(val_str) == 4 and val <= 0xFFFF:
                    if addr + 1 > 255:
                        err.append(f"Line {i}: Out of range")
                        continue
                    prog.append((addr, (val >> 8) & 0xFF))
                    prog.append((addr + 1, val & 0xFF))
                else:
                    err.append(f"Line {i}: Invalid value length")
                    continue

        if len(err) > 0:
            raise ValueError("\n".join(err))

        self.reset()
        for addr, val in prog:
            self.write(addr, val)