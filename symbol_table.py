"""Таблица символов: R0–R15, SP, LCL, ARG, THIS, THAT, SCREEN, KBD."""


class SymbolTable:
    _PREDEFINED = {
        **{f"R{i}": i for i in range(16)},
        "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
        "SCREEN": 0x4000, "KBD": 0x6000,
    }

    def __init__(self):
        self._table = dict(self._PREDEFINED)

    def add_entry(self, symbol: str, address: int) -> None:
        self._table[symbol] = address

    def contains(self, symbol: str) -> bool:
        return symbol in self._table

    def get_address(self, symbol: str) -> int:
        try:
            return self._table[symbol]
        except KeyError:
            raise ValueError(f"Unknown symbol: {symbol}")