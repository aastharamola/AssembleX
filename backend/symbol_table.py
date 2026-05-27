class SymbolTable:
    def __init__(self, start_address=0x2000):
        self.symbols = {}
        self.current_address = start_address

    def set_address(self, identifier):
        if identifier not in self.symbols:
            self.symbols[identifier] = self.current_address
            self.current_address += 1
        return self.symbols[identifier]

    def get_address(self, identifier):
        return self.symbols.get(identifier, None)

    def get_all(self):
        return {k: f"{v:04X}H" for k, v in self.symbols.items()}