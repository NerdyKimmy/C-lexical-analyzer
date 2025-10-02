from enum import Enum
from dataclasses import dataclass
from typing import List


class TokenType(Enum):
    KEYWORD = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"
    CHAR = "CHAR"
    OPERATOR = "OPERATOR"
    PUNCTUATION = "PUNCTUATION"
    PREPROCESSOR = "PREPROCESSOR"
    COMMENT = "COMMENT"
    ERROR = "ERROR"
    WHITESPACE = "WHITESPACE"


@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int


class CLexer:
    def __init__(self):
        self.keywords = {
            'auto', 'break', 'case', 'char', 'const', 'continue', 'default', 'do',
            'double', 'else', 'enum', 'extern', 'float', 'for', 'goto', 'if',
            'int', 'long', 'register', 'return', 'short', 'signed', 'sizeof', 'static',
            'struct', 'switch', 'typedef', 'union', 'unsigned', 'void', 'volatile', 'while'
        }

        self.operators = [
            '++', '--', '==', '!=', '<=', '>=', '&&', '||', '<<', '>>', '+=', '-=',
            '*=', '/=', '%=', '&=', '|=', '^=', '<<=', '>>=', '->', '+', '-', '*',
            '/', '%', '=', '<', '>', '!', '&', '|', '^', '~', '?', ':'
        ]

        self.punctuation = ['(', ')', '{', '}', '[', ']', ';', ',', '.']

        self.colors = {
            TokenType.KEYWORD: '\033[94m',  # Синій
            TokenType.IDENTIFIER: '\033[0m',  # Звичайний
            TokenType.NUMBER: '\033[92m',  # Зелений
            TokenType.STRING: '\033[91m',  # Червоний
            TokenType.CHAR: '\033[91m',  # Червоний
            TokenType.OPERATOR: '\033[0m',  # Звичайний
            TokenType.PUNCTUATION: '\033[0m',  # Звичайний
            TokenType.PREPROCESSOR: '\033[95m',  # Фіолетовий
            TokenType.COMMENT: '\033[90m',  # Сірий
            TokenType.ERROR: '\033[41m\033[97m',  # Білий на червоному фоні
            TokenType.WHITESPACE: '\033[0m'  # Білий
        }

        self.reset_color = '\033[0m'

    def tokenize(self, source_code: str) -> List[Token]:
        tokens = []
        i = 0
        line = 1
        column = 1

        while i < len(source_code):
            token_line = line
            token_column = column

            if source_code[i].isspace():
                whitespace = ''
                while i < len(source_code) and source_code[i].isspace():
                    if source_code[i] == '\n':
                        line += 1
                        column = 1
                    else:
                        column += 1
                    whitespace += source_code[i]
                    i += 1
                tokens.append(Token(TokenType.WHITESPACE, whitespace, token_line, token_column))
                continue

            if source_code[i] == '#':
                directive = ''
                while i < len(source_code) and source_code[i] != '\n':
                    directive += source_code[i]
                    column += 1
                    i += 1
                tokens.append(Token(TokenType.PREPROCESSOR, directive, token_line, token_column))
                continue

            if i < len(source_code) - 1 and source_code[i:i + 2] == '/*':
                comment = '/*'
                i += 2
                column += 2
                while i < len(source_code) - 1:
                    if source_code[i:i + 2] == '*/':
                        comment += '*/'
                        i += 2
                        column += 2
                        break
                    if source_code[i] == '\n':
                        line += 1
                        column = 1
                    else:
                        column += 1
                    comment += source_code[i]
                    i += 1
                tokens.append(Token(TokenType.COMMENT, comment, token_line, token_column))
                continue

            if i < len(source_code) - 1 and source_code[i:i + 2] == '//':
                comment = ''
                while i < len(source_code) and source_code[i] != '\n':
                    comment += source_code[i]
                    column += 1
                    i += 1
                tokens.append(Token(TokenType.COMMENT, comment, token_line, token_column))
                continue

            if source_code[i] == '"':
                string = '"'
                i += 1
                column += 1
                escaped = False
                while i < len(source_code):
                    if source_code[i] == '\\' and not escaped:
                        escaped = True
                        string += source_code[i]
                        i += 1
                        column += 1
                        continue
                    if source_code[i] == '"' and not escaped:
                        string += source_code[i]
                        i += 1
                        column += 1
                        break
                    if source_code[i] == '\n':
                        line += 1
                        column = 1
                    else:
                        column += 1
                    escaped = False
                    string += source_code[i]
                    i += 1
                tokens.append(Token(TokenType.STRING, string, token_line, token_column))
                continue

            if source_code[i] == "'":
                char = "'"
                i += 1
                column += 1
                escaped = False
                while i < len(source_code):
                    if source_code[i] == '\\' and not escaped:
                        escaped = True
                        char += source_code[i]
                        i += 1
                        column += 1
                        continue
                    if source_code[i] == "'" and not escaped:
                        char += source_code[i]
                        i += 1
                        column += 1
                        break
                    escaped = False
                    char += source_code[i]
                    column += 1
                    i += 1
                tokens.append(Token(TokenType.CHAR, char, token_line, token_column))
                continue

            # Числа
            if source_code[i].isdigit() or (i < len(source_code) - 1 and source_code[i:i + 2] == '0x'):
                num = ''

                # Шістнадцяткові числа
                if i < len(source_code) - 1 and source_code[i:i + 2] == '0x':
                    num = '0x'
                    i += 2
                    column += 2
                    while i < len(source_code) and source_code[i] in '0123456789ABCDEFabcdef':
                        num += source_code[i]
                        i += 1
                        column += 1
                else:
                    # Десяткові числа та числа з плаваючою крапкою
                    while i < len(source_code) and (source_code[i].isdigit() or source_code[i] == '.'):
                        num += source_code[i]
                        i += 1
                        column += 1

                    # Експоненційна нотація
                    if i < len(source_code) and source_code[i] in 'eE':
                        num += source_code[i]
                        i += 1
                        column += 1
                        if i < len(source_code) and source_code[i] in '+-':
                            num += source_code[i]
                            i += 1
                            column += 1
                        while i < len(source_code) and source_code[i].isdigit():
                            num += source_code[i]
                            i += 1
                            column += 1

                    # Суфікси (f, F, l, L, u, U)
                    if i < len(source_code) and source_code[i] in 'fFlLuU':
                        num += source_code[i]
                        i += 1
                        column += 1

                tokens.append(Token(TokenType.NUMBER, num, token_line, token_column))
                continue

            found_op = False
            for length in [3, 2, 1]:
                if i + length <= len(source_code):
                    substr = source_code[i:i + length]
                    if substr in self.operators:
                        tokens.append(Token(TokenType.OPERATOR, substr, token_line, token_column))
                        i += length
                        column += length
                        found_op = True
                        break
            if found_op:
                continue

            if source_code[i] in self.punctuation:
                tokens.append(Token(TokenType.PUNCTUATION, source_code[i], token_line, token_column))
                i += 1
                column += 1
                continue

            if source_code[i].isalpha() or source_code[i] == '_':
                identifier = ''
                while i < len(source_code) and (source_code[i].isalnum() or source_code[i] == '_'):
                    identifier += source_code[i]
                    i += 1
                    column += 1

                token_type = TokenType.KEYWORD if identifier in self.keywords else TokenType.IDENTIFIER
                tokens.append(Token(token_type, identifier, token_line, token_column))
                continue

            # error
            tokens.append(Token(TokenType.ERROR, source_code[i], token_line, token_column))
            i += 1
            column += 1

        return tokens

    def print_colored(self, tokens: List[Token]):
        print("\n=== РОЗФАРБОВАНИЙ КОД ===\n")
        for token in tokens:
            if token.type != TokenType.WHITESPACE:
                print(f"{self.colors[token.type]}{token.value}{self.reset_color}", end='')
            else:
                print(token.value, end='')
        print("\n")

    def print_tokens(self, tokens: List[Token]):
        """Виводить список токенів"""
        print("\n=== СПИСОК ЛЕКСЕМ ===\n")
        print(f"{'№':<5} {'Рядок':<8} {'Стовпець':<10} {'Тип':<20} {'Значення'}")
        print("-" * 80)

        token_number = 1
        for token in tokens:
            if token.type != TokenType.WHITESPACE:  # Пропускаємо пробіли для читабельності
                value_display = repr(token.value) if token.type in [TokenType.STRING, TokenType.CHAR] else token.value
                if len(value_display) > 30:
                    value_display = value_display[:27] + '...'

                print(f"{token_number:<5} {token.line:<8} {token.column:<10} {token.type.value:<20} {value_display}")
                token_number += 1

    def print_statistics(self, tokens: List[Token]):
        """Виводить статистику"""
        print("\n=== СТАТИСТИКА ===\n")

        stats = {}
        errors = []

        for token in tokens:
            if token.type != TokenType.WHITESPACE:
                if token.type not in stats:
                    stats[token.type] = 0
                stats[token.type] += 1

                if token.type == TokenType.ERROR:
                    errors.append(token)

        for token_type, count in sorted(stats.items(), key=lambda x: x[0].value):
            print(f"{token_type.value:<20}: {count}")

        if errors:
            print("\n=== ПОМИЛКИ ===\n")
            for error in errors:
                print(f"Рядок {error.line}, стовпець {error.column}: нерозпізнаний символ '{error.value}'")


if __name__ == "__main__":
    import sys
    import os

    if len(sys.argv) < 2:
        print("Використання: python script.py <файл.c>")
        print("Необхідно вказати файл")
        sys.exit(1)
    else:
        filename = sys.argv[1]

        if not os.path.exists(filename):
            print(f"Помилка: файл '{filename}' не знайдено!")
            sys.exit(1)

        if not filename.endswith('.c'):
            print(f"Попередження: файл '{filename}' не має розширення .c")

        try:
            with open(filename, 'r', encoding='utf-8') as f:
                code = f.read()
            print(f"Аналіз файлу: {filename}\n")
        except Exception as e:
            print(f"Помилка при читанні файлу: {e}")
            sys.exit(1)

    lexer = CLexer()
    tokens = lexer.tokenize(code)

    lexer.print_colored(tokens)

    lexer.print_tokens(tokens)

    lexer.print_statistics(tokens)