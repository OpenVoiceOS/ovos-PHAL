"""Compare the tables and examples of the pages with the source files.

Standard library only. The package is read as text, never imported.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []


def same(what, documented, source):
    print(f"compared {what}: {len(source)} item(s)")
    if documented != source:
        errors.append(f"{what}\n  pages:  {documented}\n  source: {source}")


def rows(page, first_header):
    """Rows of the table whose header starts with `first_header`, backticks removed."""
    out, inside = [], False
    for line in (ROOT / page).read_text().splitlines():
        cells = [c.strip().replace("`", "") for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == first_header:
            inside = True
        elif inside and set(cells[0]) != {"-"}:
            out.append(cells)
    if not out:
        errors.append(f"{page}: no table with the header {first_header}")
    return out


def classdef(path, name):
    tree = ast.parse((ROOT / path).read_text())
    return next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name)


def signature(path, name):
    init = next(n for n in classdef(path, name).body
                if isinstance(n, ast.FunctionDef) and n.name == "__init__")
    args = init.args.args[1:]
    return {a.arg: ast.unparse(d).replace("'", '"')
            for a, d in zip(args, init.args.defaults)}


project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
extras = {k: v for k, v in project["optional-dependencies"].items() if k != "test"}
packages = sorted((extra, re.split(r"[<>=]", req)[0])
                  for extra, reqs in extras.items() for req in reqs)
plugin_rows = rows("docs/plugins.md", "Extra")
same("extras and packages", sorted((r[0], r[1]) for r in plugin_rows), packages)

# constructor arguments
phal = signature("ovos_PHAL/service.py", "PHAL")
admin = signature("ovos_PHAL/admin.py", "AdminPHAL")
same("constructor arguments",
     [r[:3] for r in rows("docs/python.md", "Argument")],
     [[name, phal[name], admin[name]] for name in phal])

# commands, groups and names of the two services
commands = sorted(project["scripts"])
same("commands in README", sorted(r[0] for r in rows("README.md", "Command")), commands)
service = (ROOT / "ovos_PHAL/service.py").read_text()
installers = re.search(r'installer_service = "(\w+)" if self\.skill_id == "PHAL\.admin" \\\s+else "(\w+)"',
                       service).groups()
same("process and installer names",
     [r[:3] for r in rows("docs/bus-messages.md", "Command")],
     [["ovos_PHAL", phal["skill_id"].strip('"'), installers[1]],
      ["ovos_PHAL_admin", admin["skill_id"].strip('"'), installers[0]]])
queries = [f"mycroft.{sig['skill_id'].strip(chr(34))}.{q}"
           for sig in (phal, admin) for q in ("is_alive", "is_ready", "all_loaded")]
same("status queries", [r[0] for r in rows("docs/bus-messages.md", "Query")], queries)

# plugin names in the JSON examples, keys in the key tables
names = {r[2] for r in plugin_rows}
blocks = 0
for page in PAGES:
    text = page.read_text()
    for body in re.findall(r"^```json\n(.*?)^```", text, re.S | re.M):
        section = dict(json.loads(body)["PHAL"])
        used = list(section.pop("admin", {})) + list(section)
        blocks += 1
        for name in used:
            if name not in names:
                errors.append(f"{page.name}: unknown plugin name {name}")
    for body in re.findall(r"^```python\n(.*?)^```", text, re.S | re.M):
        for node in ast.walk(ast.parse(body)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_PHAL":
                source = (ROOT / "ovos_PHAL/__init__.py").read_text()
                for alias in node.names:
                    if not re.search(rf"^from ovos_PHAL\.\w+ import .*\b{alias.name}\b", source, re.M):
                        errors.append(f"{page.name}: ovos_PHAL has no {alias.name}")
        blocks += 1
    for target in re.findall(r"\]\((?!http)([^)#]+)", text):
        if not (page.parent / target).exists():
            errors.append(f"{page.name}: broken link {target}")
print(f"checked {blocks} code block(s) in {len(PAGES)} page(s)")

documented_keys = sorted({r[0].split(".")[-1]
                          for page in ("README.md", "docs/configuration.md")
                          for r in rows(page, "Key")
                          if r[0].startswith("PHAL.") and not r[0].endswith(">")})
read_keys = sorted({k for path in ("ovos_PHAL/service.py", "ovos_PHAL/admin.py")
                    for k in re.findall(r'config\.get\("(\w+)"\)', (ROOT / path).read_text())})
same("plugin block keys the services read", documented_keys, read_keys)

for error in errors:
    print("FAIL", error)
sys.exit(1 if errors else 0)
