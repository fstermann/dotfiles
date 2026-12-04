"""MessageDisplay hook: color reply lines that start with a status glyph."""

import json
import re
import sys

COLORS = {"●": "32", "◐": "33", "○": "31"}  # green, yellow, red
HEADLINE = re.compile(r"^(\s*)([●◐○]) (.*)$")
CODE_SPAN = re.compile(r"(`[^`]+`)")
SPACE_OR_PUNCTUATION = re.compile(r"[\s\W]*")


def color_after_lead(text, color):
    """A color code right after a closing ** keeps markdown from closing bold text that ends in punctuation."""
    lead = SPACE_OR_PUNCTUATION.match(text).group()
    if lead == text:
        return text
    return lead + color + text[len(lead):]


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
                out.append("**")
                if not bold_open:
                    piece = color_after_lead(piece, color)
            out.append(piece)
    return "".join(out)


def paint(line):
    match = HEADLINE.match(line)
    if not match:
        return line
    indent, glyph, rest = match.groups()
    color = f"\x1b[{COLORS[glyph]}m"
    painted = recolor_after_spans(rest, color)
    # A space keeps a closing ** that follows punctuation from being read as an opening one.
    reset = " \x1b[0m" if painted.rstrip().endswith("**") else "\x1b[0m"
    return f"{indent}{color}{glyph} {painted}{reset}"


delta = json.load(sys.stdin).get("delta", "")
painted = "\n".join(paint(line) for line in delta.split("\n"))
print(json.dumps({"hookSpecificOutput": {"hookEventName": "MessageDisplay", "displayContent": painted}}))
