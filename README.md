# SQL Injection Detection Compiler

A static analysis tool that detects SQL injection vulnerabilities at compile-time using taint analysis and data-flow tracking.

## ✨ Features

- **Lexical Analysis**: Tokenizes source code into meaningful tokens
- **Syntax Analysis**: Builds Abstract Syntax Tree (AST) from tokens
- **Semantic Analysis**: Creates symbol tables and tracks variable scopes
- **Taint Analysis**: Tracks data flow from untrusted sources (user input) to sensitive sinks (SQL execution)
- **Vulnerability Detection**: Identifies SQL injection vulnerabilities with detailed reports
- **Batch Processing**: Analyze multiple files at once
- **Detailed Reports**: Comprehensive vulnerability reports with recommendations

## 🚀 Getting Started

### Prerequisites

- Python 3.7 or higher
- No external dependencies required (uses only Python standard library)

### Analyze a Single File


python sql_injection_detector.py <source_file>

**Example:**

python sql_injection_detector.py test_cases/vulnerable1.txt


### Using Main.py (Alternative with Enhanced Reports)

python main.py <source_file>

**Example:**

python main.py test_cases/safe1.txt

### Batch Analysis (Analyze Multiple Files)

python main.py <directory>

**Example:**

python main.py test_cases/

## 🧪 Test Cases

The project includes 8+ test cases demonstrating various scenarios:

### Vulnerable Cases
- **vulnerable1.txt**: Direct SQL injection with string concatenation
- **vulnerable2.txt**: Multiple input sources in SQL query
- **vulnerable3.txt**: Nested function calls with tainted data
- **vulnerable4.txt**: Conditional SQL injection

### Safe Cases
- **safe1.txt**: Proper input sanitization
- **safe2.txt**: Parameterized queries
- **safe3.txt**: Multiple sanitization methods
- **safe4.txt**: Safe string operations
