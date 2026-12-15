from float8 import FloatOverflow, float_topla


class CPU:
    def __init__(self, memory):
        self.memory = memory
        self.registers = [0] * 16
        self.pc = 0x00
        self.ir = 0x0000
        self.halted = False
        self.step_count = 0
        self.max_steps = 1000
        self.last_overflow = False
        self.last_disasm = ""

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

    def disassemble(self, ir=None):
        # Komutu ekrana basmalık okunur yazıya çeviriyor
        inst = self.ir if ir is None else (ir & 0xFFFF)
        opcode = (inst >> 12) & 0xF
        r = (inst >> 8) & 0xF
        x = (inst >> 4) & 0xF
        y = inst & 0xF
        xy = inst & 0xFF
        if opcode == 0x1:
            return f"LOAD R{r:X} = [{xy:02X}]"
        if opcode == 0x2:
            return f"LOAD R{r:X} = {xy:02X}"
        if opcode == 0x3:
            return f"STORE [R{r:X}] -> {xy:02X}"
        if opcode == 0x4:
            return f"MOVE R{r:X} -> R{y:X}"
        if opcode == 0x5:
            return f"ADD R{r:X} = R{x:X} + R{y:X}"
        if opcode == 0x6:
            return f"FADD R{r:X} = R{x:X} + R{y:X}"
        if opcode == 0x7:
            return f"OR R{r:X} = R{x:X} | R{y:X}"
        if opcode == 0x8:
            return f"AND R{r:X} = R{x:X} & R{y:X}"
        if opcode == 0x9:
            return f"XOR R{r:X} = R{x:X} ^ R{y:X}"
        if opcode == 0xA:
            return f"ROR R{r:X} by {y:X}"
        if opcode == 0xB:
            return f"JMP R{r:X}==R0 -> {xy:02X}"
        if opcode == 0xC:
            return "HALT"
        return f"UNKNOWN ({inst:04X})"

    def decode_and_execute(self):
        # İlk hane opcode, kalan üçü işlenenler
        self.last_overflow = False
        self.last_disasm = self.disassemble(self.ir)
        opcode = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        x = (self.ir >> 4) & 0xF
        y = self.ir & 0xF
        xy = self.ir & 0xFF
        
        # 1: XY adresindeki bellek değerini R yazmacına çekiyor
        if opcode == 0x1:
           self.registers[r] = self.read_byte(xy)
           return
        # 2: XY değerini direkt R yazmacına atıyor
        if opcode == 0x2:
            self.registers[r] = xy & 0xFF
            return
        # 0x3: R'deki değeri XY bellek adresine yazıyor
        if opcode == 0x3:
            self.write_byte(xy, self.registers[r])
            return
        # 4: Yazmaçtaki değeri diğer yazmaca kopyalıyor
        if opcode == 0x4:
            self.registers[y] = self.registers[r] & 0xFF
            return
        # 5: X ve Y'yi two's complement toplayıp R'ye yazıyor
        if opcode == 0x5:
            a = self.registers[x] & 0xFF
            b = self.registers[y] & 0xFF
            sa = a - 256 if a & 0x80 else a
            sb = b - 256 if b & 0x80 else b
            toplam = sa + sb
            if toplam < -128 or toplam > 127:
                self.last_overflow = True
            self.registers[r] = toplam & 0xFF
            return

        # 6: X ve Y'deki 8-bit float'ları toplayıp R'ye atıyor
        if opcode == 0x6:
            try:
                self.registers[r] = float_topla(self.registers[x], self.registers[y]) & 0xFF
            except FloatOverflow:
                self.last_overflow = True
                raise
            return

        # 7: X ve Y'ye bitsel OR basıp sonucu R'ye koyuyor
        if opcode == 0x7:
            self.registers[r] = (self.registers[x] | self.registers[y]) & 0xFF
            return

        # 8: X ve Y'ye bitsel AND basıp sonucu R'ye koyuyor
        if opcode == 0x8:
            self.registers[r] = (self.registers[x] & self.registers[y]) & 0xFF
            return

        # 9: X ve Y'ye bitsel XOR basıp sonucu R'ye koyuyor
        if opcode == 0x9:
            self.registers[r] = (self.registers[x] ^ self.registers[y]) & 0xFF
            return

        # A: R'yi sağa döndürüyor
        if opcode == 0xA:
            val = self.registers[r] & 0xFF
            shift = y & 0x07
            if shift:
                val = ((val >> shift) | (val << (8 - shift))) & 0xFF
            self.registers[r] = val
            return

        # B: R ile R0 eşitse PC'yi XY'ye zıplatıyor
        if opcode == 0xB:
            if self.registers[r] == self.registers[0]:
                self.pc = xy
            return

        # C: İşlemciyi durduruyor (halt)
        if opcode == 0xC:
            self.halted = True
            return

        raise ValueError(f"INVALID INSTRUCTION at PC={self.pc:02X}")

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
        except (ValueError, FloatOverflow):
            self.pc = pc_before_fetch
            raise

    def run(self):
        while not self.halted and self.step_count < self.max_steps:
            self.step()
