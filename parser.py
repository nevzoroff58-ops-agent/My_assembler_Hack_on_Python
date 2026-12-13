"""Парсер .asm: убирает комментарии и пробелы, классифицирует команды."""
from enum import Enum, auto


class CommandType(Enum):
    A_COMMAND = auto()
    C_COMMAND = auto()
    L_COMMAND = auto()


class Parser:
    def __init__(self, input_file: str):
        self._entries: list[tuple[str, int]] = []
        with open(input_file, encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, start=1):
                line = line.split("//", 1)[0]
                line = "".join(line.split())       # удаляем все пробелы
                if line:
                    self._entries.append((line, lineno))

        self._pos = -1
        self._current_text = ""
        self._current_line = 0
        self._current_type: CommandType | None = None

    def has_more_commands(self) -> bool:
        return self._pos + 1 < len(self._entries)

    def advance(self) -> None:
        self._pos += 1
        self._current_text, self._current_line = self._entries[self._pos]
        if self._current_text.startswith("@"):
            self._current_type = CommandType.A_COMMAND
        elif self._current_text.startswith("("):
            self._current_type = CommandType.L_COMMAND
        else:
            self._current_type = CommandType.C_COMMAND

    def command_type(self) -> CommandType:
        return self._current_type

    def line(self) -> int:
        return self._current_line

    def symbol(self) -> str:
        if self._current_type == CommandType.A_COMMAND:
            return self._current_text[1:]
        if self._current_type == CommandType.L_COMMAND:
            if not self._current_text.endswith(")"):
                raise ValueError(
                    f"line {self._current_line}: malformed label, missing ')': {self._current_text}"
                )
            return self._current_text[1:-1]
        raise RuntimeError("symbol() called on a C-instruction")

    def dest(self) -> str:
        eq = self._current_text.find("=")
        return self._current_text[:eq] if eq >= 0 else ""

    def comp(self) -> str:
        raw = self._current_text
        semi = raw.find(";")
        if semi >= 0:
            raw = raw[:semi]
        eq = raw.find("=")
        return raw[eq + 1:] if eq >= 0 else raw

    def jump(self) -> str:
        semi = self._current_text.find(";")
        return self._current_text[semi + 1:] if semi >= 0 else ""