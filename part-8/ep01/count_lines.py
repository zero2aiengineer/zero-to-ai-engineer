"""Count code lines (not blank, not comments, not docstrings) in helper.py and service.py,
and the lines of the one model call. Backs the "5 of our 68 lines" claim in Production #1."""
import ast, pathlib
HERE = pathlib.Path(__file__).parent
def code_lines(p):
    src = (HERE / p).read_text(); tree = ast.parse(src); doc = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body \
           and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) \
           and isinstance(n.body[0].value.value, str):
            doc.update(range(n.body[0].lineno, n.body[0].end_lineno + 1))
    return [i for i, l in enumerate(src.splitlines(), 1)
            if l.strip() and not l.strip().startswith("#") and i not in doc]
total = sum(len(code_lines(p)) for p in ["helper.py", "service.py"])
call = next(n for n in ast.walk(ast.parse((HERE / "helper.py").read_text()))
            if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "create")
print("code lines:", total, "| model call lines:", call.end_lineno - call.lineno + 1)
