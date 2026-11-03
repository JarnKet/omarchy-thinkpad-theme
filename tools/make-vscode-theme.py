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
UI = {
    "button.hoverBackground": GRAY,
    "editor.selectionBackground": "#ffffff26",
    "editor.inactiveSelectionBackground": "#ffffff14",
    "selection.background": "#ffffff26",
    "terminal.selectionBackground": "#ffffff2e",
    "terminal.inactiveSelectionBackground": "#ffffff14",
    "editor.lineHighlightBackground": "#ffffff0d",
    "editorInlayHint.parameterForeground": "{muted}",
    "editorInlayHint.parameterBackground": "#ffffff0d",
    "editorInlayHint.typeForeground": "{muted}",
    "editorInlayHint.typeBackground": "#ffffff0d",
}
for n in range(1, 7):
    UI[f"editorBracketHighlight.foreground{n}"] = GRAY
    UI[f"editorBracketPairGuide.activeBackground{n}"] = GRAY + "60"
    UI[f"editorBracketPairGuide.background{n}"] = GRAY + "20"


def palette(colors):
    out = subprocess.run(["omarchy-theme-color", "--file", colors, "--all"], check=True, capture_output=True, text=True)
    return dict(line.split("\t", 1) for line in out.stdout.splitlines() if "\t" in line)


def fill(template, values):
    return re.sub(r"\{\{\s*(\w+)\s*\}\}", lambda m: values[m.group(1)], template)


def recolor(theme, values):
    def color(slot):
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
    for key, value in UI.items():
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
        theme = recolor(theme, values)
    with open(args.out, "w") as f:
        json.dump(theme, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    sys.exit(main())
