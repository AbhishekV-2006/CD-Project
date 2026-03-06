from dataclasses import dataclass
from typing import List, Optional, Any


@dataclass
class ASTNode:
    """Base class for all AST nodes."""
    line: int
    column: int


@dataclass
class Program(ASTNode):
    """Root node representing entire program."""
    functions: List['FunctionDef']


@dataclass
class FunctionDef(ASTNode):
    """Function definition node."""
    name: str
    parameters: List['Parameter']
    return_type: Optional[str]
    body: List['Statement']


@dataclass
class Parameter(ASTNode):
    """Function parameter."""
    name: str
    param_type: str


@dataclass
class Statement(ASTNode):
    """Base class for statements."""
    pass


@dataclass
class VariableDecl(Statement):
    """Variable declaration: int x = expr;"""
    var_type: str
    name: str
    initializer: Optional['Expression']


@dataclass
class Assignment(Statement):
    """Assignment statement: x = expr;"""
    target: str
    value: 'Expression'


@dataclass
class IfStatement(Statement):
    """If-else statement."""
    condition: 'Expression'
    then_block: List[Statement]
    else_block: Optional[List[Statement]]


@dataclass
class WhileStatement(Statement):
    """While loop."""
    condition: 'Expression'
    body: List[Statement]


@dataclass
class ReturnStatement(Statement):
    """Return statement."""
    value: Optional['Expression']


@dataclass
class ExpressionStatement(Statement):
    """Expression used as a statement."""
    expression: 'Expression'


@dataclass
class Expression(ASTNode):
    """Base class for expressions."""
    pass


@dataclass
class Identifier(Expression):
    """Variable reference."""
    name: str


@dataclass
class Literal(Expression):
    """Literal value (string, int, bool)."""
    value: Any
    literal_type: str  # 'string', 'int', 'bool'


@dataclass
class BinaryOp(Expression):
    """Binary operation (e.g., a + b, a ++ b)."""
    operator: str
    left: Expression
    right: Expression


@dataclass
class FunctionCall(Expression):
    """Function call expression."""
    function_name: str
    arguments: List[Expression]
    
    # Categorize function calls for taint analysis
    def is_taint_source(self) -> bool:
        taint_sources = {
            'get_input', 'get_user_input', 'read_param', 'get_request'
        }
        return self.function_name in taint_sources
    
    def is_sanitizer(self) -> bool:
        sanitizers = {
            'sanitize', 'escape_sql', 'parameterize'
        }
        return self.function_name in sanitizers
    
    def is_sql_execution(self) -> bool:
        sql_executors = {
            'execute_sql', 'query'
        }
        return self.function_name in sql_executors
