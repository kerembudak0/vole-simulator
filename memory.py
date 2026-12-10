# memory.py - Vole simulator proje 256-bayt

class Memory:
    def __init__(self):
        self.cells = [0] * 256
        self.initial_cells = [0] * 256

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

                try:
                    addr = int(parts[0].strip(), 16)
                    val = int(parts[1].strip(), 16)
                except ValueError:
                    err.append(f"Line {i}: Invalid hex")
                    continue

                if addr < 0 or addr > 255 or val < 0 or val > 255:
                    err.append(f"Line {i}: Out of range")
                    continue

                prog.append((addr, val))

        if len(err) > 0:
            raise ValueError("\n".join(err))

        for addr, val in prog:
            self.write(addr, val)

        self.save_snapshot()