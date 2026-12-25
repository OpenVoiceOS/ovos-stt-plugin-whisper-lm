#!/usr/bin/env python3
"""Compare the README and the docs pages with the source. Reads files as text and AST only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK",
           "kab", "hi-IN", "bn-IN", "mwr"]
errors = []
compared = []


def check(name, got, expected):
    compared.append(name)
    if got != expected:
        errors.append(f"{name}: page has {got!r}, source has {expected!r}")


def table(text, header):
    """Rows of the markdown table whose header starts with `header`."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


def blocks(text, lang):
    return re.findall(rf"^```{lang}\n(.*?)^```", text, re.S | re.M)


def code(cell):
    return re.findall(r"`([^`]*)`", cell)


def render(node):
    """A string constant or f-string, with `{lang}` written as `<lang>`."""
    if isinstance(node, ast.Constant):
        return node.value
    return "".join(p.value if isinstance(p, ast.Constant) else f"<{p.value.id}>"
                   for p in node.values)


# source facts
project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
(plugin, target), = project["entry-points"]["opm.stt"].items()
package, class_name = target.split(":")
tree = ast.parse((ROOT / package / "__init__.py").read_text())
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name)
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}

keys, defaults = {"lang"}, {}
for node in ast.walk(methods["__init__"]):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        key = node.args[0].value
        keys.add(key)
        if len(node.args) > 1:
            defaults[key] = node.args[1].value

assigned, langs = {}, set()
for node in ast.walk(methods["__init__"]):
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        name, value = node.targets[0].id, node.value
        if name == "langs":
            langs = set(ast.literal_eval(value))
        elif isinstance(value, (ast.Constant, ast.JoinedStr)):
            assigned.setdefault(name, []).append(render(value))
lm_file, = assigned["lm_model"]
lm_repo, = assigned["lm_repo"]
auto_model, = [v for v in assigned["model"] if "<lang>" in v]
fallback_model, = [v for v in assigned["model"] if "<lang>" not in v]
available = set(ast.literal_eval(methods["available_languages"].body[0].value))
check("language sets in the source", sorted(langs), sorted(available))

# README
readme = (ROOT / "README.md").read_text()
check("install line", re.findall(r"uv pip install --prerelease=allow (\S+)", readme),
      [project["name"]])
rows = {code(r[0])[0]: r for r in table(readme, "| Key |")}
check("config keys", sorted(rows), sorted(keys))
for key, value in defaults.items():
    check(f"default of {key}", code(rows[key][1]), [str(value)])
check("default of use_cuda", code(rows["use_cuda"][1]), ["false"])
check("default of model", code(rows["model"][1])[:2], [auto_model, fallback_model])
check("default of lm_model", code(rows["lm_model"][1]), [lm_file])
check("repository of lm_model", lm_repo in code(rows["lm_repo"][2]), True)

# models page
models = (ROOT / "docs" / "models.md").read_text()
language_rows = table(models, "| Language |")
tags = [code(r[0])[0] for r in language_rows]
check("leader languages first", tags[:len(LEADERS)], LEADERS)
check("other languages", tags[len(LEADERS):], sorted(available))
for tag, row in zip(tags, language_rows):
    lang = tag.split("-")[0]
    if lang in available:
        expected = [f"`{lm_file.replace('<lang>', lang)}`",
                    f"`{auto_model.replace('<lang>', lang)}`"]
    else:
        expected = ["not supported", "not supported"]
    check(f"row {tag}", row[1:], expected)
sizes = re.findall(r"`(5gram-\w+\.bin)` \(", models)
check("n-gram files with a size", sorted(sizes),
      sorted(lm_file.replace("<lang>", lang) for lang in available))
flow, = blocks(models, "mermaid")
for value in (lm_file.replace("<lang>", "{lang}"), auto_model.replace("<lang>", "{lang}"),
              fallback_model, lm_repo):
    check(f"flow chart names {value}", value in flow, True)

# code blocks of all pages
pages = {p: (ROOT / p).read_text() for p in
         ["README.md", "docs/models.md", "docs/python.md"]}
for page, text in pages.items():
    for i, block in enumerate(blocks(text, "json")):
        stt = json.loads(block)["stt"]
        check(f"{page} json {i} module", stt["module"], plugin)
        check(f"{page} json {i} unknown keys", sorted(set(stt[plugin]) - keys), [])
        for key in set(stt[plugin]) & set(defaults):
            check(f"{page} json {i} {key}", stt[plugin][key], defaults[key])
    for i, block in enumerate(blocks(text, "python")):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module == package:
                check(f"{page} python {i} import", [a.name for a in node.names], [class_name])
            if isinstance(node, ast.Call) and ast.unparse(node.func) == class_name:
                used = {k.value for k in node.args[0].keys}
                check(f"{page} python {i} unknown keys", sorted(used - keys), [])

# Python page
members = [code(r[0])[0] for r in table(pages["docs/python.md"], "| Member |")]
args = methods["execute"].args
signature = [a.arg for a in args.args[1:]]
check("execute signature", members[1],
      f"execute({signature[0]}, {signature[1]}={ast.literal_eval(args.defaults[0])})")
check("member names", [m.split("(")[0] for m in members],
      [class_name, "execute", "transcribe", "available_languages"])

print(f"compared {len(compared)} items: {', '.join(compared)}")
for error in errors:
    print("FAIL", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
