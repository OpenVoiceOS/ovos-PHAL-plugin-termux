#!/usr/bin/env python3
"""Compare the tables and examples of the pages with the plugin source.

Reads the source as text and AST. It does not import the plugin.
Exits 1 on a difference.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "ovos_PHAL_plugin_termux" / "__init__.py").read_text()
README = (ROOT / "README.md").read_text()
PAGE = (ROOT / "docs" / "bus-messages.md").read_text()

tree = ast.parse(SOURCE)
errors = []


def check(label, expected, found):
    if expected != found:
        errors.append(f"{label}: source {expected!r}, page {found!r}")


def rows(text, header):
    """Cells of each row of each table whose first header cell is `header`."""
    out, active = [], False
    for line in text.splitlines():
        if not line.startswith("|"):
            active = False
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] == header:
            active = True
        elif active and not cells[0].startswith("---"):
            out.append(cells)
    return out


def calls(node, attribute):
    for n in ast.walk(node):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == attribute:
            yield n


plugin = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "TermuxPlugin")
methods = {n.name: n for n in plugin.body if isinstance(n, ast.FunctionDef)}

# configuration keys and defaults; `enabled` belongs to the PHAL service, not to this source
defaults = {}
for call in calls(plugin, "get"):
    if ast.unparse(call.func.value) == "self.config":
        value = ast.literal_eval(call.args[1]) if len(call.args) > 1 else False
        defaults[ast.literal_eval(call.args[0])] = value
documented = {r[0].strip("`"): json.loads(r[1].strip("`")) for r in rows(README, "Key")}
documented.pop("enabled", None)
check("config keys and defaults", defaults, documented)

block = json.loads(re.search(r"```json\n(.*?)```", README, re.S).group(1))
entry = re.search(r"PLUGIN_ENTRY_POINT = '([^=]+)=", (ROOT / "setup.py").read_text()).group(1)
check("entry point name in the JSON block", [entry], list(block["PHAL"]))
for key, value in block["PHAL"].get(entry, {}).items():
    check(f"JSON value of {key}", defaults.get(key), value)

# handled messages
handlers = {}
for call in calls(methods["__init__"], "on"):
    handlers[ast.literal_eval(call.args[0])] = call.args[1].attr
check("handled messages", sorted(handlers), sorted(r[0].strip("`") for r in rows(PAGE, "Message")))

# sent messages
sent = set()
for node in ast.walk(plugin):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "Message":
        sent.add(ast.literal_eval(node.args[0]))
for call in calls(plugin, "reply"):
    sent.add(ast.literal_eval(call.args[0]))
for topic, method in handlers.items():
    if list(calls(methods[method], "response")):
        sent.add(topic + ".response")
# Message("mycroft.volume.get") is a call of the plugin's own handler, not an emit
sent.discard("mycroft.volume.get")
check("sent messages", sorted(sent), sorted(r[0].strip("`") for r in rows(PAGE, "Sent message")))

# data defaults of the volume messages
table = {r[0].strip("`"): r[1] for r in rows(PAGE, "Message")}
for topic, method in handlers.items():
    for call in calls(methods[method], "get"):
        if ast.unparse(call.func.value) != "message.data" or len(call.args) < 2:
            continue
        key = ast.literal_eval(call.args[0])
        found = re.search(rf"`{key}` \(default `([^`]+)`\)", table.get(topic, ""))
        check(f"{topic} default of {key}", ast.literal_eval(call.args[1]),
              json.loads(found.group(1)) if found else None)

# handlers without a message parameter must be the ones documented as not vibrating
broken = sorted(t for t, m in handlers.items() if len(methods[m].args.args) == 1)
check("events without vibration", broken,
      sorted(r[0].strip("`") for r in rows(PAGE, "Message") if r[2] == "No vibration."))

# every topic of the README example is one that the plugin handles or sends
example = re.search(r"```python\n(.*?)```", README, re.S).group(1)
ast.parse(example)
for topic in re.findall(r'"((?:mycroft|ovos)\.[a-z_.]+)"', example):
    if topic not in handlers and topic not in sent:
        errors.append(f"README example uses unknown message {topic}")

print(f"compared {len(defaults)} config keys, {len(handlers)} handled and {len(sent)} sent messages")
for error in errors:
    print(error)
sys.exit(1 if errors else 0)
