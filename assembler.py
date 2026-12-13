"""Двухпроходный ассемблер Hack (Nand2Tetris)."""
import sys
from parser import Parser, CommandType
from symbol_table import SymbolTable
from code import Code

VARIABLE_BASE = 16


def _to_binary16(value: int) -> str:
    return format(value, "016b")


def assemble(input_file: str, output_file: str) -> None:
    symbol_table = SymbolTable()
    code = Code()

    # ---- Pass 1: только метки ----
    first = Parser(input_file)
    rom_address = 0
    while first.has_more_commands():
        first.advance()
        if first.command_type() == CommandType.L_COMMAND:
            label = first.symbol()
            if not symbol_table.contains(label):
                symbol_table.add_entry(label, rom_address)
        else:
            rom_address += 1

    # ---- Pass 2: код + переменные ----
    second = Parser(input_file)
    next_variable = VARIABLE_BASE
    with open(output_file, "w", encoding="utf-8") as out:
        while second.has_more_commands():
            second.advance()
            ct = second.command_type()

            if ct == CommandType.A_COMMAND:
                symbol = second.symbol()
                if symbol and symbol[0].isdigit():
                    address = int(symbol)
                else:
                    if not symbol_table.contains(symbol):
                        symbol_table.add_entry(symbol, next_variable)
                        next_variable += 1
                    address = symbol_table.get_address(symbol)
                if not 0 <= address <= 0x7FFF:
                    raise ValueError(
                        f"line {second.line()}: A-instruction address out of 0..32767 range: {address}"
                    )
                binary = _to_binary16(address)

            elif ct == CommandType.C_COMMAND:
                binary = (
                    "111"
                    + code.comp(second.comp())
                    + code.dest(second.dest())
                    + code.jump(second.jump())
                )

            else:  # L_COMMAND — кода не даёт
                continue

            out.write(binary + "\n")


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python assembler.py <file.asm>", file=sys.stderr)
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = (
        input_file[:-4] + ".hack" if input_file.endswith(".asm")
        else input_file + ".hack"
    )

    try:
        assemble(input_file, output_file)
    except OSError as e:
        print(f"I/O error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"{input_file}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()