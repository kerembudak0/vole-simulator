class CPU:
    def __init__(self, memory):
        self.memory = memory
        self.registers = [0] * 16
        self.pc = 0x00
        self.ir = 0x0000
        self.halted = False
        self.step_count = 0
        self.max_steps = 1000

    def read_byte(self, addr):
        addr &= 0xFF
        if hasattr(self.memory, "read"):
            return self.memory.read(addr)
        return self.memory[addr]

    def write_byte(self, addr, value):
        addr &= 0xFF
        value &= 0xFF
        if hasattr(self.memory, "write"):
            self.memory.write(addr, value)
        elif isinstance(self.memory, list):
            self.memory[addr] = value

    def fetch(self):
        hi = self.read_byte(self.pc)
        lo = self.read_byte((self.pc + 1) & 0xFF)
        self.ir = (hi << 8) | lo
        self.pc = (self.pc + 2) & 0xFF

    def decode_and_execute(self):
        # komutun ilk hanesi islem kodu, kalan 3 hane islenenler
        opcode = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        x = (self.ir >> 4) & 0xF
        y = self.ir & 0xF
        xy = self.ir & 0xFF

        # 4: yazmac degerini hedef yazmaca kopyala
        if opcode == 0x4:
            self.registers[y] = self.registers[r] & 0xFF
            return

        # B: R degeri R0 ile ayniysa PC'yi XY adresine al
        if opcode == 0xB:
            if self.registers[r] == self.registers[0]:
                self.pc = xy
            return

        # C: Programi durdur
        if opcode == 0xC:
            self.halted = True
            return

        raise ValueError(f"INVALID INSTRUCTION at PC={self.pc:02X}"))

    def step(self):
        if self.halted:
            return
        if self.step_count >= self.max_steps:
            raise RuntimeError("STEP LIMIT REACHED")

        pc_before_fetch = self.pc
        self.fetch()
        self.step_count += 1
        try:
            self.decode_and_execute()
        except ValueError:
            self.pc = pc_before_fetch
            raise

    def run(self):
        while not self.halted and self.step_count < self.max_steps:
            self.step()
