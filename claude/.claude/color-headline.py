"""MessageDisplay hook: color reply lines that start with a status glyph."""

import json
import re
import sys

COLORS = {"●": "32", "◐": "33", "○": "31"}  # green, yellow, red
HEADLINE = re.compile(r"^(\s*)([●◐○]) (.*)$")
CODE_SPAN = re.compile(r"(`[^`]+`)")


def recolor_after_spans(text, color):
    """Markdown is styled after this hook, and each styled span ends with a color reset."""
    out = []
    bold_open = False
    for index, part in enumerate(CODE_SPAN.split(text)):
        if index % 2:
            out.append(part + color)
            continue
        for position, piece in enumerate(part.split("**")):
            if position:
                bold_open = not bold_open
                out.append("**" if bold_open else "**" + color)
            out.append(piece)
    return "".join(out)


def paint(line):
    match = HEADLINE.match(line)
    if not match:
        return line
    indent, glyph, rest = match.groups()
    color = f"\x1b[{COLORS[glyph]}m"
    return f"{indent}{color}{glyph} {recolor_after_spans(rest, color)}\x1b[0m"


delta = json.load(sys.stdin).get("delta", "")
painted = "\n".join(paint(line) for line in delta.split("\n"))
print(json.dumps({"hookSpecificOutput": {"hookEventName": "MessageDisplay", "displayContent": painted}}))
