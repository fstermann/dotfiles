"""MessageDisplay hook: color reply lines that start with a status glyph."""

import json
import re
import sys

COLORS = {"●": "32", "◐": "33", "○": "31"}  # green, yellow, red
HEADLINE = re.compile(r"^(\s*)([●◐○]) (.*)$")


def paint(line):
    match = HEADLINE.match(line)
    if not match:
        return line
    indent, glyph, rest = match.groups()
    return f"{indent}\x1b[{COLORS[glyph]}m{glyph} {rest}\x1b[0m"


delta = json.load(sys.stdin).get("delta", "")
painted = "\n".join(paint(line) for line in delta.split("\n"))
print(json.dumps({"hookSpecificOutput": {"hookEventName": "MessageDisplay", "displayContent": painted}}))
