# Thinkpad — an Omarchy theme

A black desktop in white and gray, with a single TrackPoint-red accent used only
where attention matters, and real color in code and terminals so you can read
them.

![Thinkpad theme preview](preview.png)

## Install

```bash
omarchy theme install https://github.com/JarnKet/omarchy-thinkpad-theme
```

Cycle its wallpapers with `omarchy theme bg next`.

### Light edition

`light/` holds Thinkpad Light, the same theme in print: black ink on white
paper, the one red dot, and the same wallpapers printed black on white. An
Omarchy theme has one mode, so the light edition is a second theme beside this
one. Link it in, then switch between the two with the theme menu or a toggle
of your own:

```bash
ln -s ~/.config/omarchy/themes/thinkpad/light ~/.config/omarchy/themes/thinkpad-light
omarchy theme set thinkpad-light
```

![Thinkpad Light preview](light/preview.png)

### Boot and login screens

Omarchy 4.6 and later draw the disk-unlock and login screens themselves
(omarchy-splash and greetd, which replaced Plymouth and SDDM). They take the
theme's colors on every theme change, with no sudo: black and white, and the
Omarchy logo in the ThinkPad red (`splash_accent` in `colors.toml`). Omarchy
draws that logo in code, so the ThinkPad wordmark below no longer reaches it.

On Omarchy 4.5 and earlier, the wordmark could be put on the Plymouth and SDDM
screens with `omarchy plymouth set by theme thinkpad` (sudo, rebuilds the
initramfs; undo with `omarchy plymouth reset`).

![Boot screen preview](preview-unlock.png)

## Palette

| Role              | Hex       | Inspiration                  |
|-------------------|-----------|------------------------------|
| background        | `#000000` | Vantablack                   |
| foreground        | `#EDEDED` | Key legends, softened        |
| selection         | `#2A2A2A` | Keyboard deck                |
| accent            | `#8D8D8D` | Graphite                     |
| muted             | `#8F8F8F` | Comments, hints              |
| red               | `#E3241A` | TrackPoint / logo dot red    |
| bright red        | `#FF5A4F` | Error text                   |
| green             | `#58C760` | Strings                      |
| blue              | `#62A6FF` | Types, constants             |
| magenta           | `#B675F1` | Functions                    |
| bright magenta    | `#F05B8D` | Keywords                     |
| yellow, orange    | `#F99902` | Warnings, changed lines      |
| cyan              | `#14CBB7` | Terminal cyan                |

Every text color here is at least 4.5:1 against the black background. The syntax
hues follow the community [Vercel theme](https://github.com/gantoreno/vscode-vercel)
for VS Code.

## Where the color goes

Only into what you read: code and terminal output. In VS Code, keywords are pink,
functions purple, types and constants blue, strings green, and most identifiers
stay near-white. Neovim, Helix and the terminals use the same hues from
`colors.toml`, with Omarchy's own mapping of them to code.

Everything around that stays black, white and gray: the bar, popups, menus,
notifications, btop boxes and the wallpapers.

## Where the red goes

The active window border, the selected launcher and menu row, the lock screen
while typing, notification countdowns, bar modules calling for attention, btop
at peak load, and errors (including terminal red).

## Files

- `colors.toml`: the palette. Omarchy generates Hyprland borders, terminals,
  Neovim (aether.nvim), Chromium, Helix, gum, etc. from it.
- `vscode-theme.json`: VS Code, rendered by `tools/make-vscode-theme.py` from
  Omarchy's template and `colors.toml`, with the Vercel-style roles above.
  Run it again after changing the palette.
- `shell.toml`: bar, popups, menus, notifications, and lock screen.
  Keep it in sync with `colors.toml`.
- `btop.theme`: a monochrome btop on black.
- `icons.theme`: `Yaru-gray`, as in Vantablack.
- `unlock.png`, `preview-unlock.png`: boot and login screen logo (the
  wallpaper's ASCII wordmark in its dotted frame) and its preview, rendered
  by `tools/make-unlock.sh` from `tools/wordmark.svg`.
- `preview.png`: the theme switcher thumbnail.
- `tools/make-preview.sh`: regenerates `preview.png` (takes over the screen
  for about 10 seconds). `tools/palette.sh` prints the terminal palette.
- `backgrounds/`: thirteen ASCII wallpapers, all drawn the same way: every
  mark is a character on one monospace grid (braille dots for land, shading
  and fills, box-drawing for keys and traces), black, white and grays, and
  one thing in TrackPoint red. None of them carries a name, a model or a
  place; they render the same on any machine.
  1. **world**: the time-zone map, the world in braille cut into 24 hour
     columns, the date line in red, Yamato Lab's zone lit, the wordmark over it
  2. **trackpoint**: the red nub up close, among G, H and B
  3. **hinge**: a lid opening from closed to flat, every 30 degrees
  4. **bento**: the shokado bento box the design came from, one red plum
  5. **keyboard**: the keyboard from above, TrackPoint, buttons and touchpad
  6. **orbit**: a space station over the curve of the Earth, its orbit in red
  7. **notepad**: the pocket notepad with THINK on its cover, and a pencil
  8. **exploded**: the base taken apart into its six layers
  9. **mountains**: ridges going back into the haze, a red sun behind them
  10. **setup**: a setup utility, the TrackPoint row selected
  11. **halftone**: the wordmark's i blown up until the print shows
  12. **drop**: a closed laptop dropped from 122 cm, landing on a corner
  13. **source**: a wall of source code, the TrackPoint driver
- `tools/make-ascii-wallpaper.py`: draws them into `backgrounds/`
  (`make-ascii-wallpaper.py all`, or name the ones to redo).
  `--light` prints them black on white into `light/backgrounds/`.
  `--boot-logo` draws `unlock.png`.
- `light/`: Thinkpad Light, a theme of its own with the same files:
  `colors.toml` (Vercel's syntax hues as they print on white), `shell.toml`
  and `btop.theme` (the dark ones with every gray turned over), and
  `vscode-theme.json` (`make-vscode-theme.py --colors light/colors.toml
  --out light/vscode-theme.json`). `preview.png` is `omarchy agent look
  theme`'s drawing of it.
- `tools/world-land.png`: the land for the world map and the globe, from
  Natural Earth's 1:50m land and lakes, rasterized at 10 pixels per degree.

## Developing

Link a checkout instead of installing, so edits apply on the next
`omarchy theme set thinkpad`:

```bash
ln -s ~/Projects/thinkpad-theme ~/.config/omarchy/themes/thinkpad
```

## Credits

Not affiliated with or endorsed by Lenovo. ThinkPad, TrackPoint, and Lenovo
are trademarks of Lenovo. The wordmark outline comes from
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:ThinkPad_Logo.svg),
where it is a public-domain text logo. Map data from
[Natural Earth](https://www.naturalearthdata.com/) (public domain).

## License

The theme files are MIT licensed; see [LICENSE](LICENSE).
