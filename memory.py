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
        pass