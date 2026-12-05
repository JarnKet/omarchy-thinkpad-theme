#!/usr/bin/env python3
"""Render vscode-theme.json: Omarchy's VS Code theme with Vercel's restraint.

Omarchy fills its template from colors.toml, which gives every syntax role its
own hue. This fills the same template, then recolors the roles the way the
Vercel theme does: keywords pink, functions purple, types and constants blue,
strings green, and most identifiers left near-white, so code has color while
the window around it stays black, white and gray.

A theme that ships this file keeps it: Omarchy doesn't render over it.

Usage: tools/make-vscode-theme.py [--colors colors.toml] [--out vscode-theme.json] [--plain]

--plain stops after filling the template, which should match what Omarchy
renders from the same colors.
"""

import argparse
import json
import os
import re
import subprocess
import sys

THEME_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = "/usr/share/omarchy/default/themed/vscode-theme.json.tpl"

GRAY = "#a1a1a1"    # punctuation and brackets: quiet, but readable on black
LIGHT_GRAY = "#737373"  # the same role on white (light/colors.toml), at 4.7:1

# Token rules of the template, by name, and the palette slot each role takes.
# Anything not listed keeps the template's color.
ROLES = {
    "bright_magenta": ["Keyword", "Keyword Control", "Keyword Import", "Keyword Operator", "Storage Modifier",
                       "String Interpolation", "SQL Keyword", "C Preprocessor"],
    "magenta": ["Function", "Function Builtin", "Function Method", "Function Decorator", "Tag Attribute", "CSS Pseudo",
                "Rust Macro", "Shell Command", "Shell Builtin", "Make Target", "Python Magic", "C# Attribute"],
    "blue": ["Variable Constant", "Enum Member", "Type", "Type Builtin", "Type Class", "Type Interface", "Type Enum",
             "Type Parameter", "Namespace", "Constant Numeric", "Constant Boolean", "Constant Builtin",
             "Constant Character Escape", "String Regexp", "Support", "Tag", "CSS Property", "CSS Selector", "CSS Units",
             "JSON Key Level 0", "JSON Key Level 1", "JSON Key Level 2", "JSON Key Level 3", "JSON Key Level 4",
             "JSON Key Level 5+", "Markdown Heading", "Markdown Link", "Rust Lifetime", "YAML Key", "TOML Key",
             "TOML Table", "INI Section", "INI Key", "Go Package", "GraphQL Type"],
    "green": ["Constant Character", "String", "Markdown Code", "Diff Inserted"],
    "foreground": ["Variable", "Variable Parameter", "Variable Property", "CSS Value", "Object Keys", "This/Self",
                   "Shell Variable", "Make Variable", "Python Self", "PHP Variable", "GraphQL Field"],
    "yellow": ["Invalid Deprecated", "Markdown List", "Diff Changed"],
    GRAY: ["Punctuation", "Operator"],
}

# Semantic tokens win over the rules above wherever a language server runs.
SEMANTIC = {
    "bright_magenta": ["keyword", "operator"],
    "magenta": ["function", "function.declaration", "function.defaultLibrary", "method", "method.declaration",
                "macro", "decorator"],
    "blue": ["class", "class.declaration", "class.defaultLibrary", "interface", "interface.declaration", "enum",
             "enumMember", "type", "type.declaration", "type.defaultLibrary", "typeParameter", "namespace", "number",
             "boolean", "regexp"],
    "green": ["string"],
    "foreground": ["parameter", "parameter.declaration", "variable", "variable.declaration", "variable.readonly",
                   "variable.defaultLibrary", "property", "property.declaration", "property.readonly"],
}

# The window: brackets stop being a rainbow, and the selection and the current
# line, which the template draws as near-black on black, can be seen. Hints
# stay gray so they don't read as code.
# On a light palette the tints are black over white instead of white over black.
def ui_colors(gray, ink):
    ui = {
        "button.hoverBackground": gray,
        "editor.selectionBackground": ink + "26",
        "editor.inactiveSelectionBackground": ink + "14",
        "selection.background": ink + "26",
        "terminal.selectionBackground": ink + "2e",
        "terminal.inactiveSelectionBackground": ink + "14",
        "editor.lineHighlightBackground": ink + "0d",
        "editorInlayHint.parameterForeground": "{muted}",
        "editorInlayHint.parameterBackground": ink + "0d",
        "editorInlayHint.typeForeground": "{muted}",
        "editorInlayHint.typeBackground": ink + "0d",
    }
    for n in range(1, 7):
        ui[f"editorBracketHighlight.foreground{n}"] = gray
        ui[f"editorBracketPairGuide.activeBackground{n}"] = gray + "60"
        ui[f"editorBracketPairGuide.background{n}"] = gray + "20"
    return ui


def palette(colors):
    out = subprocess.run(["omarchy-theme-color", "--file", colors, "--all"], check=True, capture_output=True, text=True)
    return dict(line.split("\t", 1) for line in out.stdout.splitlines() if "\t" in line)


def mix(start, end, amount):
    # omarchy-theme-set-templates' mix_color: N% (or 0..1) of the way from start to end.
    amount = float(amount[:-1]) / 100 if amount.endswith("%") else float(amount)
    if amount > 1:
        amount /= 100
    amount = min(max(amount, 0.0), 1.0)
    a = [int(start[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(end[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02x" % int(x * (1 - amount) + y * amount + 0.5) for x, y in zip(a, b))


def fill(template, values):
    # Omarchy 4.6 templates also take {{ mix|mix_strip|mix_rgb <slot> <slot> <amount> }}.
    def mixed(m):
        value = mix(values[m.group(2)], values[m.group(3)], m.group(4))
        if m.group(1) == "_strip":
            return value[1:]
        if m.group(1) == "_rgb":
            return ",".join(str(int(value[i:i + 2], 16)) for i in (1, 3, 5))
        return value
    template = re.sub(r"\{\{\s*mix(_strip|_rgb)?\s+(\w+)\s+(\w+)\s+([0-9.]+%?)\s*\}\}", mixed, template)
    return re.sub(r"\{\{\s*(\w+)\s*\}\}", lambda m: values[m.group(1)], template)


def is_light(colors_path):
    with open(colors_path) as f:
        return any(re.match(r'\s*mode\s*=\s*"light"', line) for line in f)


def recolor(theme, values, light=False):
    gray = LIGHT_GRAY if light else GRAY

    def color(slot):
        if slot == GRAY:
            return gray
        return values.get(slot, slot)

    by_name = {rule.get("name"): rule for rule in theme["tokenColors"]}
    for slot, names in ROLES.items():
        for name in names:
            by_name[name]["settings"]["foreground"] = color(slot)
    # The template's Type rule also holds storage.type (const, let), which reads
    # as a keyword; the longer scopes for primitives and classes still win.
    theme["tokenColors"].append({"name": "Storage Type", "scope": ["storage.type"],
                                 "settings": {"foreground": color("bright_magenta")}})
    # The template's list rule colors each item's whole text; only the bullet should.
    by_name["Markdown List"]["scope"] = ["punctuation.definition.list.begin.markdown"]
    for slot, names in SEMANTIC.items():
        for name in names:
            theme["semanticTokenColors"][name] = color(slot)
    for key, value in ui_colors(gray, "#000000" if light else "#ffffff").items():
        theme["colors"][key] = value.format(**values) if value.startswith("{") else value
    return theme


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--colors", default=os.path.join(THEME_DIR, "colors.toml"))
    ap.add_argument("--out", default=os.path.join(THEME_DIR, "vscode-theme.json"))
    ap.add_argument("--plain", action="store_true", help="only fill the template, as Omarchy does")
    args = ap.parse_args()

    values = palette(args.colors)
    with open(TEMPLATE) as f:
        theme = json.loads(fill(f.read(), values))
    if not args.plain:
        theme = recolor(theme, values, is_light(args.colors))
    with open(args.out, "w") as f:
        json.dump(theme, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    sys.exit(main())
