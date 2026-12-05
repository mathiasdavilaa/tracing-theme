<h1 align="center">Tracing</h1>

<p align="center">
  An OLED-first dark theme designed to sit next to any color.
</p>

---

## Why Tracing

Most dark themes have a signature hue: a blue-gray background, a purple
accent, a warm tint. That hue is what makes them clash with your wallpaper,
your browser, or the next app over, and it is why people end up switching
themes to match.

Tracing has one fixed palette built so it never needs to match anything:

1. **True black, lit from below.** The background is `#000000`, so OLED pixels
   are off. Elevation goes *up* from black: floating surfaces (popups, menus)
   get slightly lighter, and nothing is darker than the background.
2. **A monochrome interface.** Backgrounds, borders, text, cursor, selection,
   focus rings and buttons are all pure grays with zero chroma. The chrome
   never introduces a hue of its own.
3. **Color only where it means something.** Syntax, diagnostics, diffs and
   terminal output use 14 hues that share one OKLCH lightness and chroma and
   are spread around the whole color wheel. No hue is louder than another,
   and their average is neutral, so the palette as a whole leans toward no
   color.

The build fails if a change breaks these properties (see
[Guarantees](#guarantees)).

## Palette

### Neutrals

| Name | Hex | Used for |
| --- | --- | --- |
| `base` | `#000000` | Main background, side panels, status bars |
| `mantle` | `#0e0e0e` | Floating surfaces: popups, menus, hovers |
| `surface0` | `#171717` | Current line, subtle fills, borders |
| `surface1` | `#222222` | Inactive selection, inputs, ANSI black |
| `surface2` | `#2e2e2e` | Visible borders, scrollbar thumbs |
| `overlay0` | `#4d4d4d` | Line numbers, guides |
| `overlay1` | `#696969` | Disabled text, placeholders |
| `overlay2` | `#868686` | Comments, subtle text |
| `subtext0` | `#ababab` | Labels, secondary text, punctuation |
| `subtext1` | `#cacaca` | Sub-headlines, ANSI white |
| `text` | `#e8e8e8` | Body text |

### Hues

All hues have OKLCH L = 0.80 and C = 0.07: muted enough to sit quietly next
to anything, saturated enough to tell syntax apart. The bright variants
(L = 0.88, C = 0.045) are used for ANSI bright colors.

| Name | Hex | Bright |
| --- | --- | --- |
| `red` | `#e8acaa` | `#f4cdca` |
| `orange` | `#e3b295` | `#f1d0bd` |
| `amber` | `#d8b88b` | `#e9d4b7` |
| `yellow` | `#c8bf8b` | `#ded9b7` |
| `lime` | `#b2c695` | `#d0ddbe` |
| `green` | `#a0cba5` | `#c4e0c7` |
| `teal` | `#8ccdbe` | `#b9e2d7` |
| `cyan` | `#86cbd3` | `#b6e1e6` |
| `sky` | `#90c6e3` | `#bbddf0` |
| `blue` | `#a2c0eb` | `#c6d9f6` |
| `indigo` | `#b4b9eb` | `#d1d5f5` |
| `violet` | `#c6b4e4` | `#ddd1f1` |
| `magenta` | `#d7aed5` | `#e9cee7` |
| `pink` | `#e3acc0` | `#f1ccd9` |

The machine-readable palette is in [`palette.json`](palette.json). CSS custom
properties are in [`ports/css/tracing.css`](ports/css/tracing.css).

## Ports

| App | File | Install |
| --- | --- | --- |
| Alacritty | [`ports/alacritty/tracing.toml`](ports/alacritty) | `import = ["path/to/tracing.toml"]` under `[general]` |
| base16 | [`ports/base16/tracing.yaml`](ports/base16) | Use with any tinted-theming builder (e.g. `tinty`) |
| CSS | [`ports/css/tracing.css`](ports/css) | `@import` it and use the `--tracing-*` variables |
| Design tokens | [`ports/tokens/tracing.tokens.json`](ports/tokens) | DTCG format, for Figma plugins and Style Dictionary |
| fish | [`ports/fish/Tracing.theme`](ports/fish) | Copy to `~/.config/fish/themes/`, run `fish_config theme save Tracing` |
| foot | [`ports/foot/tracing.ini`](ports/foot) | `include=path/to/tracing.ini` |
| fzf | [`ports/fzf/tracing.sh`](ports/fzf) | `source` it from your shell rc |
| fuzzel | [`ports/fuzzel/tracing.ini`](ports/fuzzel) | `include=path/to/tracing.ini` under `[main]` |
| Ghostty | [`ports/ghostty/tracing`](ports/ghostty) | Copy to `~/.config/ghostty/themes/`, set `theme = tracing` |
| GTK 3 / 4 | [`ports/gtk/tracing.css`](ports/gtk) | Copy next to `gtk.css` in `gtk-3.0/` and `gtk-4.0/`, add `@import "tracing.css";` |
| Helix | [`ports/helix/tracing.toml`](ports/helix) | Copy to `~/.config/helix/themes/`, set `theme = "tracing"` |
| KDE / Qt | [`ports/kde/Tracing.colors`](ports/kde) | Copy to `~/.local/share/color-schemes/`, run `plasma-apply-colorscheme Tracing` |
| kitty | [`ports/kitty/Tracing.conf`](ports/kitty) | Copy to `~/.config/kitty/themes/`, run `kitten themes Tracing` |
| Neovim | [`ports/neovim`](ports/neovim) | Add the folder to your runtimepath, run `:colorscheme tracing` |
| niri | [`ports/niri/tracing.kdl`](ports/niri) | Copy to `~/.config/niri/`, add `include "tracing.kdl"` at the end of `config.kdl` |
| Starship | [`ports/starship/tracing.toml`](ports/starship) | Paste the table into `starship.toml`, set `palette = "tracing"` |
| tmux | [`ports/tmux/tracing.conf`](ports/tmux) | `source-file path/to/tracing.conf` |
| Vesktop / Vencord | [`ports/vesktop/tracing.theme.css`](ports/vesktop) | Copy to the themes folder, enable it after system24 or midnight |
| VS Code | [`ports/vscode`](ports/vscode) | Copy the folder to `~/.vscode/extensions/tracing`, pick "Tracing" |
| Waybar | [`ports/waybar/tracing.css`](ports/waybar) | `@import "tracing.css";` in `style.css`, use `@base`, `@text`, … |
| WezTerm | [`ports/wezterm/tracing.toml`](ports/wezterm) | Copy to `~/.config/wezterm/colors/`, set `color_scheme = "Tracing"` |
| Windows Terminal | [`ports/windows-terminal/tracing.json`](ports/windows-terminal) | Add the object to `schemes` in `settings.json` |
| Zed | [`ports/zed/themes/tracing.json`](ports/zed) | Copy to `~/.config/zed/themes/`, pick "Tracing" |

Terminal ports set full opacity: a transparent terminal lets the wallpaper
light up the pixels behind your text, which defeats the point on OLED.

With lazy.nvim, Neovim can load the port straight from the repo:

```lua
{ "mathiasdavilaa/tracing-theme", config = function(plugin)
    vim.opt.rtp:append(plugin.dir .. "/ports/neovim")
    vim.cmd.colorscheme("tracing")
end }
```

## Guarantees

`scripts/build.py` checks these on every build and fails if any is broken.
Contrast values are WCAG 2 ratios.

| Property | Requirement |
| --- | --- |
| `text` on `base` | ≥ 15 : 1 |
| `text` on `mantle` (popups) | ≥ 12 : 1 |
| `text` on the selection | ≥ 9 : 1 |
| every hue on `base` | ≥ 9 : 1 |
| every hue on the selection | ≥ 6 : 1 |
| `base` on every hue (badges, mode pills) | ≥ 9 : 1 |
| `overlay2` (comments) on `base` | ≥ 4.5 : 1 |
| core syntax colors (keyword, function, type, string, number, property, parameter) | ≥ 0.045 apart in OKLab (currently 0.052) |
| color cast: mean of all hues in OKLab | ≤ 0.012 (currently 0.0007) |
| interface colors (cursor, focus, selection) | zero chroma |

The thresholds are in [`src/palette.toml`](src/palette.toml).

## Development

Tracing needs only Python 3.11 or later, with no packages.

```sh
python3 scripts/build.py           # regenerate palette.json and ports/
python3 scripts/build.py --list    # print the palette with swatches
python3 scripts/build.py --check   # what CI runs
```

On Nix, `nix develop` gives you a shell with Python, and `nix flake check`
runs the check.

Repository layout:

```
src/palette.toml   source of truth: OKLCH values, UI, ANSI map, roles, checks
templates/         one .tmpl per generated file
ports/             generated, committed (do not edit by hand)
palette.json       generated, committed
scripts/build.py   converter, template renderer and checks
docs/              style guide
```

To add a port, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
