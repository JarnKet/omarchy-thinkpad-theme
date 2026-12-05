# Thinkpad Light

The light edition of the Thinkpad theme one folder up: black ink on white
paper in grays, the one TrackPoint-red dot for focus and errors, and code in
Vercel's syntax hues as they print on white.

It is a theme of its own, because an Omarchy theme has one mode. Link it next
to the dark one:

```bash
ln -s ~/.config/omarchy/themes/thinkpad/light ~/.config/omarchy/themes/thinkpad-light
```

Everything here is made from the files one folder up. Edit those first, then
redo this folder:

- `backgrounds/`: `../tools/make-ascii-wallpaper.py all --light`
- `vscode-theme.json`: `../tools/make-vscode-theme.py --colors light/colors.toml --out light/vscode-theme.json`
- `shell.toml`, `btop.theme`: the dark files with each gray turned over
  (black ↔ white, borders `#333333` → `#d4d4d4`); scrims stay black at 0.2.
