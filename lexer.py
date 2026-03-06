
import ply.lex as lex
from dataclasses import dataclass
from typing import List


@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int
    
    def __repr__(self):
        return f"Token({self.type}, '{self.value}', L{self.line}:{self.column})"


class Lexer:
    
    # Reserved keywords
    reserved = {
        'function': 'FUNCTION',
        'return': 'RETURN',
        'if': 'IF',
        'else': 'ELSE',
        'while': 'WHILE',
        'for': 'FOR',
        'int': 'INT',
        'string': 'STRING',
        'bool': 'BOOL',
        'true': 'TRUE',
        'false': 'FALSE',
        # SQL-related functions
        'execute_sql': 'EXECUTE_SQL',
        'query': 'QUERY',
        # Input sources (taint sources)
        'get_input': 'GET_INPUT',
        'get_user_input': 'GET_USER_INPUT',
        'read_param': 'READ_PARAM',
        'get_request': 'GET_REQUEST',
        # Sanitization functions
        'sanitize': 'SANITIZE',
        'escape_sql': 'ESCAPE_SQL',
        'parameterize': 'PARAMETERIZE',
    }
    
    # Token list
    tokens = [
        'IDENTIFIER',
        'INTEGER_LITERAL',
        'STRING_LITERAL',
        'BOOLEAN_LITERAL',
        # Operators
        'ASSIGN', 'PLUS', 'MINUS', 'MULTIPLY', 'DIVIDE', 'CONCAT',
        'EQUALS', 'NOT_EQUALS', 'LESS_THAN', 'GREATER_THAN',
        # Delimiters
        'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE', 'SEMICOLON', 'COMMA',
    ] + list(reserved.values())
    
    # Token rules
    t_ASSIGN = r'='
    t_CONCAT = r'\+\+'
    t_PLUS = r'\+'
    t_MINUS = r'-'
    t_MULTIPLY = r'\*'
    t_DIVIDE = r'/'
    t_EQUALS = r'=='
    t_NOT_EQUALS = r'!='
    t_LESS_THAN = r'<'
    t_GREATER_THAN = r'>'
    t_LPAREN = r'\('
    t_RPAREN = r'\)'
    t_LBRACE = r'\{'
    t_RBRACE = r'\}'
    t_SEMICOLON = r';'
    t_COMMA = r','
    
    # Ignored characters (spaces and tabs)
    t_ignore = ' \t\r'
    
    def __init__(self):
        self.lexer = None
        self.tokens_list: List[Token] = []
        self.last_newline_pos = 0
    
    def t_COMMENT(self, t):
        r'//[^\n]*'
        pass  # Ignore comments
    
    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)
        self.last_newline_pos = t.lexer.lexpos
    
    def t_STRING_LITERAL(self, t):
        r'"([^"\\]|\\.)*"|\'([^\'\\]|\\.)*\''
        # Remove quotes and handle escape sequences
        quote_char = t.value[0]
        raw_value = t.value[1:-1]
        
        # Process escape sequences
        value = raw_value.replace('\\n', '\n')
        value = value.replace('\\t', '\t')
        value = value.replace('\\\\', '\\')
        value = value.replace(f'\\{quote_char}', quote_char)
        
        t.value = value
        return t
    
    def t_INTEGER_LITERAL(self, t):
        r'\d+'
        t.value = t.value
        return t
    
    def t_IDENTIFIER(self, t):
        r'[a-zA-Z_][a-zA-Z_0-9]*'
        # Check for reserved words
        t.type = self.reserved.get(t.value, 'IDENTIFIER')
        # Map true/false to BOOLEAN_LITERAL
        if t.type in ('TRUE', 'FALSE'):
            t.type = 'BOOLEAN_LITERAL'
        return t
    
    def t_error(self, t):
        column = t.lexpos - self.last_newline_pos + 1
        raise SyntaxError(f"Illegal character '{t.value[0]}' at line {t.lineno}, column {column}")
    
    def build(self):
        self.lexer = lex.lex(module=self)
        return self.lexer
    
    def tokenize(self, source_code: str) -> List[Token]:
        """
        Tokenize source code and return list of Token objects.
        Compatible with the original Lexer interface.
        """
        if not self.lexer:
            self.build()
        
        self.lexer.input(source_code)
        self.tokens_list = []
        self.last_newline_pos = 0
        
        for tok in self.lexer:
            column = tok.lexpos - self.last_newline_pos + 1
            self.tokens_list.append(Token(
                type=tok.type,
                value=tok.value,
                line=tok.lineno,
                column=column
            ))
        
        # Add EOF token for compatibility
        last_line = self.lexer.lineno if self.tokens_list else 1
        last_col = 1
        if self.tokens_list:
            last_col = self.tokens_list[-1].column + len(str(self.tokens_list[-1].value))
        
        self.tokens_list.append(Token(
            type='EOF',
            value='',
            line=last_line,
            column=last_col
        ))
        
        return self.tokens_list


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Read file from command line
        filepath = sys.argv[1]
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            print(f"Tokenizing: {filepath}")
            print("=" * 60)
            
            lexer = Lexer()
            tokens = lexer.tokenize(source_code)
            
            print(f"\nGenerated {len(tokens)} tokens:\n")
            for i, token in enumerate(tokens, 1):
                print(f"{i:3d}. {token}")
            
            print("\n" + "=" * 60)
            print("Lexical analysis complete!")
            
        except FileNotFoundError:
            print(f"Error: File '{filepath}' not found")
            sys.exit(1)
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        print("Lexer for Static SQL Injection Detection Compiler")
        print("Usage: python lexer.py <source_file>")
        print("\nExample: python lexer.py test_cases/safe1.txt")
