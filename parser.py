
import ply.yacc as yacc
from typing import List, Optional
from lexer import Lexer
from ast_nodes import *


class Parser:
    def __init__(self):
        self.lexer = Lexer()
        self.lexer.build()
        self.tokens = self.lexer.tokens
        self.parser = None
    
    # Grammar rules
    precedence = (
        ('left', 'EQUALS', 'NOT_EQUALS', 'LESS_THAN', 'GREATER_THAN'),
        ('left', 'PLUS', 'MINUS', 'CONCAT'),
        ('left', 'MULTIPLY', 'DIVIDE'),
    )
    
    def p_program(self, p):
        '''program : function_list'''
        p[0] = Program(functions=p[1], line=1, column=1)
    
    def p_function_list(self, p):
        '''function_list : function_list function
                        | function'''
        if len(p) == 3:
            p[0] = p[1] + [p[2]]
        else:
            p[0] = [p[1]]
    
    def p_function(self, p):
        '''function : FUNCTION IDENTIFIER LPAREN parameters RPAREN LBRACE statements RBRACE'''
        p[0] = FunctionDef(
            name=p[2],
            parameters=p[4],
            return_type=None,
            body=p[7],
            line=p.lineno(1),
            column=1
        )
    
    def p_parameters(self, p):
        '''parameters : parameter_list
                     | empty'''
        p[0] = p[1] if p[1] else []
    
    def p_parameter_list(self, p):
        '''parameter_list : parameter_list COMMA parameter
                         | parameter'''
        if len(p) == 4:
            p[0] = p[1] + [p[3]]
        else:
            p[0] = [p[1]]
    
    def p_parameter(self, p):
        '''parameter : type IDENTIFIER'''
        p[0] = Parameter(
            name=p[2],
            param_type=p[1],
            line=p.lineno(1),
            column=1
        )
    
    def p_type(self, p):
        '''type : INT
               | STRING
               | BOOL'''
        p[0] = p[1]
    
    def p_statements(self, p):
        '''statements : statements statement
                     | empty'''
        if len(p) == 3 and p[1]:
            p[0] = p[1] + ([p[2]] if p[2] else [])
        elif len(p) == 3:
            p[0] = [p[2]] if p[2] else []
        else:
            p[0] = []
    
    def p_statement(self, p):
        '''statement : variable_decl
                    | assignment
                    | if_statement
                    | while_statement
                    | return_statement
                    | expression_statement'''
        p[0] = p[1]
    
    def p_variable_decl(self, p):
        '''variable_decl : type identifier_or_keyword ASSIGN expression SEMICOLON
                        | type identifier_or_keyword SEMICOLON'''
        if len(p) == 6:
            p[0] = VariableDecl(
                var_type=p[1],
                name=p[2],
                initializer=p[4],
                line=p.lineno(1),
                column=1
            )
        else:
            p[0] = VariableDecl(
                var_type=p[1],
                name=p[2],
                initializer=None,
                line=p.lineno(1),
                column=1
            )
    
    def p_assignment(self, p):
        '''assignment : identifier_or_keyword ASSIGN expression SEMICOLON'''
        p[0] = Assignment(
            target=p[1],
            value=p[3],
            line=p.lineno(1),
            column=1
        )
    
    def p_if_statement(self, p):
        '''if_statement : IF LPAREN expression RPAREN LBRACE statements RBRACE
                       | IF LPAREN expression RPAREN LBRACE statements RBRACE ELSE LBRACE statements RBRACE'''
        if len(p) == 8:
            p[0] = IfStatement(
                condition=p[3],
                then_block=p[6],
                else_block=None,
                line=p.lineno(1),
                column=1
            )
        else:
            p[0] = IfStatement(
                condition=p[3],
                then_block=p[6],
                else_block=p[10],
                line=p.lineno(1),
                column=1
            )
    
    def p_while_statement(self, p):
        '''while_statement : WHILE LPAREN expression RPAREN LBRACE statements RBRACE'''
        p[0] = WhileStatement(
            condition=p[3],
            body=p[6],
            line=p.lineno(1),
            column=1
        )
    
    def p_return_statement(self, p):
        '''return_statement : RETURN expression SEMICOLON
                           | RETURN SEMICOLON'''
        if len(p) == 4:
            p[0] = ReturnStatement(value=p[2], line=p.lineno(1), column=1)
        else:
            p[0] = ReturnStatement(value=None, line=p.lineno(1), column=1)
    
    def p_expression_statement(self, p):
        '''expression_statement : expression SEMICOLON'''
        p[0] = ExpressionStatement(
            expression=p[1],
            line=getattr(p[1], 'line', 1),
            column=getattr(p[1], 'column', 1)
        )
    
    def p_expression_binary(self, p):
        '''expression : expression PLUS expression
                     | expression MINUS expression
                     | expression MULTIPLY expression
                     | expression DIVIDE expression
                     | expression CONCAT expression
                     | expression EQUALS expression
                     | expression NOT_EQUALS expression
                     | expression LESS_THAN expression
                     | expression GREATER_THAN expression'''
        p[0] = BinaryOp(
            operator=p[2],
            left=p[1],
            right=p[3],
            line=getattr(p[1], 'line', 1),
            column=getattr(p[1], 'column', 1)
        )
    
    def p_expression_group(self, p):
        '''expression : LPAREN expression RPAREN'''
        p[0] = p[2]
    
    def p_expression_function_call(self, p):
        '''expression : identifier_or_keyword LPAREN arguments RPAREN'''
        p[0] = FunctionCall(
            function_name=p[1],
            arguments=p[3],
            line=p.lineno(1),
            column=1
        )
    
    def p_expression_identifier(self, p):
        '''expression : identifier_or_keyword'''
        p[0] = Identifier(name=p[1], line=p.lineno(1), column=1)
    
    def p_expression_literal(self, p):
        '''expression : STRING_LITERAL
                     | INTEGER_LITERAL
                     | BOOLEAN_LITERAL'''
        if p.slice[1].type == 'STRING_LITERAL':
            p[0] = Literal(value=p[1], literal_type='string', line=p.lineno(1), column=1)
        elif p.slice[1].type == 'INTEGER_LITERAL':
            p[0] = Literal(value=int(p[1]), literal_type='int', line=p.lineno(1), column=1)
        else:  # BOOLEAN_LITERAL
            p[0] = Literal(value=p[1] == 'true', literal_type='bool', line=p.lineno(1), column=1)
    
    def p_identifier_or_keyword(self, p):
        '''identifier_or_keyword : IDENTIFIER
                                | QUERY
                                | EXECUTE_SQL
                                | GET_INPUT
                                | GET_USER_INPUT
                                | READ_PARAM
                                | GET_REQUEST
                                | SANITIZE
                                | ESCAPE_SQL
                                | PARAMETERIZE
                                | TRUE
                                | FALSE'''
        p[0] = p[1]
    
    def p_arguments(self, p):
        '''arguments : argument_list
                    | empty'''
        p[0] = p[1] if p[1] else []
    
    def p_argument_list(self, p):
        '''argument_list : argument_list COMMA expression
                        | expression'''
        if len(p) == 4:
            p[0] = p[1] + [p[3]]
        else:
            p[0] = [p[1]]
    
    def p_empty(self, p):
        '''empty :'''
        pass
    
    def p_error(self, p):
        if p:
            raise SyntaxError(f"Syntax error at '{p.value}' (line {p.lineno})")
        else:
            raise SyntaxError("Syntax error at EOF")
    
    def build(self):
        """Build the parser."""
        self.parser = yacc.yacc(module=self, debug=False, write_tables=False)
        return self.parser
    
    def parse(self, source_code: str) -> Program:
        if not self.parser:
            self.build()
        
        # Use PLY's parser directly
        result = self.parser.parse(source_code, lexer=self.lexer.lexer)
        return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Read file from command line
        filepath = sys.argv[1]
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            print(f"Parsing: {filepath}")
            print("=" * 60)
            
            parser = Parser()
            ast = parser.parse(source_code)
            
            print("\nAbstract Syntax Tree (AST):\n")
            print(ast)
            
            print("\n" + "=" * 60)
            print("Parsing complete!")
            
        except FileNotFoundError:
            print(f"Error: File '{filepath}' not found")
            sys.exit(1)
        except SyntaxError as e:
            print(f"Syntax Error: {e}")
            sys.exit(1)
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        print("Parser for Static SQL Injection Detection Compiler")
