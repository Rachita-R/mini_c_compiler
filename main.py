"""
main.py  –  Mini-C Compiler Entry Point
Stages: Lexical → Syntax → Semantic → IR (TAC)
"""

import sys
from lexer       import lexer
from parser      import parser
from semantic    import SemanticAnalyser
from ir_generator import IRGenerator

# ─────────────────────────────────────────────
#  Read source file
# ─────────────────────────────────────────────
def read_source(filename):
    try:
        with open(filename, 'r') as f:
            return f.read()
    except FileNotFoundError:
        print(f"[ERROR] File '{filename}' not found.")
        sys.exit(1)

# ─────────────────────────────────────────────
#  Stage 1 – Lexical Analysis
# ─────────────────────────────────────────────
def run_lexer(source):
    print("\n" + "═"*55)
    print("          STAGE 1: LEXICAL ANALYSIS")
    print("═"*55)

    # Table Header
    print(f"{'Line':<8} {'Token Type':<20} {'Value'}")
    print("─"*55)

    lexer.lineno = 1   # reset line number before scanning
    lexer.input(source)

    token_list = []

    for tok in lexer:
        print(f"{tok.lineno:<8} {tok.type:<20} {tok.value}")
        token_list.append(tok)

    print("═"*55)

    return token_list

# ─────────────────────────────────────────────
#  Stage 2 – Syntax Analysis (AST)
# ─────────────────────────────────────────────
def run_parser(source):
    print("\n" + "═"*55)
    print("     STAGE 2: SYNTAX ANALYSIS (AST)")
    print("═"*55)
    ast = parser.parse(source, lexer=lexer)
    print_ast(ast, indent=0)
    print("═"*55)
    return ast

def print_ast(node, indent):
    if node is None:
        return
    pad = "  " * indent
    if isinstance(node, list):
        for child in node:
            print_ast(child, indent)
        return
    if isinstance(node, tuple):
        print(f"{pad}({node[0]}")
        for child in node[1:]:
            if isinstance(child, (tuple, list)):
                print_ast(child, indent + 1)
            else:
                print(f"{pad}  {child}")
        print(f"{pad})")
    else:
        print(f"{pad}{node}")

# ─────────────────────────────────────────────
#  Stage 3 – Semantic Analysis
# ─────────────────────────────────────────────
def run_semantic(ast):
    print("\n" + "═"*55)
    print("        STAGE 3: SEMANTIC ANALYSIS")
    print("═"*55)
    analyser = SemanticAnalyser()
    analyser.analyse(ast)
    analyser.symbol_table.print_table()
    if analyser.errors:
        print(f"[SEMANTIC] {len(analyser.errors)} error(s) found.")
    else:
        print("[SEMANTIC] No errors found. ✓")
    return analyser

# ─────────────────────────────────────────────
#  Stage 4 – IR Generation (TAC)
# ─────────────────────────────────────────────
def run_ir(ast):
    print("\n" + "═"*55)
    print("      STAGE 4: INTERMEDIATE REPRESENTATION")
    print("═"*55)
    gen = IRGenerator()
    gen.generate(ast)
    gen.print_tac()

    # Also write TAC to file
    with open("output_tac.txt", "w") as f:
        for i, (op, a1, a2, res) in enumerate(gen.instructions, 1):
            f.write(f"{i:>3}: {gen._format(op, a1, a2, res)}\n")
    print("[IR] TAC also written to output_tac.txt")
    return gen



# ─────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────
if __name__ == '__main__':
    filename = sys.argv[1] if len(sys.argv) > 1 else "test_program.mc"
    source = read_source(filename)

    print(f"\n{'='*55}")
    print(f"  Mini-C Compiler  –  Source: {filename}")
    print(f"{'='*55}")
    print("Source Code:")
    print("─"*55)
    print(source)

    run_lexer(source)
    ast = run_parser(source)

    analyser = run_semantic(ast)

    if analyser.errors:
        print("\n[STOP] Fix semantic errors before IR generation.")
        print("[COMPILATION FAILED]")
    else:
        run_ir(ast)
        print("\n[DONE] Compilation complete.\n")