# Tracing style guide

Port authors should follow this guide so every app maps the palette the
same way. Templates should use **roles** (`{{ role.keyword }}`) where one
exists, rather than raw color names. Roles are defined in `src/palette.toml`.

## 1. Backgrounds and elevation

Tracing's background is true black, so elevation goes *up* in lightness.

| Layer | Color | Examples |
| --- | --- | --- |
| Ground | `base` | Editor, sidebars, panels, status bar, title bar, tab bar, terminal |
| Raised | `mantle` | Popups, menus, completion lists, hover cards, command palette, notifications |
| Fill | `surface0` | Current line, hovered row, inactive tab hover, code blocks |
| Fill (strong) | `surface1` | Selected list row, inactive selection, input fields |

Rules:

- **Do not paint panels gray.** Sidebars and status bars stay `base`.
  Separate regions with a 1px `surface0` border, not with fills. This keeps
  most of the screen off on OLED.
- Use `mantle` only for things that float above the content.
- Avoid shadows. On black they cannot be seen. Use a `surface1` or
  `surface2` border on floating surfaces instead.

## 2. Text

| Use | Color |
| --- | --- |
| Body text, code identifiers | `text` |
| Sub-headlines, ANSI white | `subtext1` |
| Labels, secondary text, punctuation | `subtext0` |
| Comments, subtle text | `overlay2` |
| Disabled text, placeholders, inlay hints | `overlay1` |
| Line numbers, indent guides | `overlay0` |
| Text on an accent fill | `base` |

Never use pure white (`#ffffff`). On OLED it blooms (halation) against black.

## 3. Interface color

Tracing's interface is monochrome. `accent` is a fixed alias for `text`, and
`selection` is `surface2`. Both have zero chroma and the build enforces it.

| Element | Color |
| --- | --- |
| Cursor, active line number, focused border, active tab marker | `accent` |
| Buttons, badges, progress bars | `accent` fill with `base` text |
| Hover on accent fills | `accent_bright` (`subtext1`) |
| Text selection | `selection` |
| Search matches | `overlay0` background |
| Fuzzy-match characters in lists | `text`, bold (underline if the app allows) with the rest of the row in `subtext0` |

**Never use a hue for interface chrome.** Hues are reserved for meaning:
syntax, diagnostics, diffs, git status, terminal output and editor modes.
This rule is what keeps Tracing neutral next to any other color.

## 4. Semantic colors

| Meaning | Role | Color |
| --- | --- | --- |
| Error | `error` | red |
| Warning | `warning` | amber |
| Info | `info` | sky |
| Hint | `hint` | teal |
| Success | `success` | green |
| Link | `link` | blue |
| Diff added | `added` | green |
| Diff modified | `modified` | amber |
| Diff removed | `removed` | red |

For diff and diagnostic *backgrounds*, use the role color at 8–16% opacity
(`{{ role.added | alpha(0.12) }}`). If the app has no alpha support, use
`{{ role.added | over(base, 0.12) }}`.

## 5. Syntax

The build checks that the core roles (keyword, function, type, string,
number, property, parameter) stay at least 0.045 apart in OKLab, because
they sit next to each other on almost every line.

| Role | Color | Notes |
| --- | --- | --- |
| `keyword` | violet | control flow, storage, declarations |
| `function` | blue | definitions and calls |
| `type` | yellow | types, classes, constructors |
| `string` | green | |
| `number` | orange | |
| `constant` | orange | booleans, enum members, constants |
| `operator` | sky | also special punctuation (`=>`, `?.`) |
| `property` | cyan | fields, members, object keys |
| `parameter` | pink | italic |
| `builtin` | red | `self`, `this`, built-in functions |
| `macro` | magenta | macros, preprocessor |
| `tag` | red | markup tags |
| `attribute` | amber | tag attributes, decorators, annotations |
| `escape` | teal | escapes, regex, interpolation |
| `namespace` | amber | modules, labels |
| `comment` | overlay2 | italic |
| `punctuation` | subtext0 | brackets, delimiters |
| `variable` | text | |

Markdown headings use `accent` in bold. Inline code uses `string`.

## 6. Terminals

| ANSI | Normal | Bright |
| --- | --- | --- |
| 0 black | `surface1` | `overlay1` |
| 1 red | `red` | `red_bright` |
| 2 green | `green` | `green_bright` |
| 3 yellow | `yellow` | `yellow_bright` |
| 4 blue | `blue` | `blue_bright` |
| 5 magenta | `violet` | `violet_bright` |
| 6 cyan | `cyan` | `cyan_bright` |
| 7 white | `subtext1` | `text` |

Background is `base`, foreground `text`, cursor `accent` with `base` text.
Terminal ports set background opacity to 100%: transparency lights up the
pixels behind the text on OLED.

Bright black is `overlay1` rather than something darker because shells
(fish autosuggestions, zsh-autosuggestions) use it for readable hint text.

## 7. Template filters

| Filter | Output |
| --- | --- |
| `{{ red }}` | `#f8a4a1` |
| `{{ red \| nohash }}` | `f8a4a1` |
| `{{ red \| upper }}` | `#F8A4A1` |
| `{{ red \| rgb }}` | `248, 164, 161` |
| `{{ red \| alpha(0.2) }}` | `#f8a4a133` |
| `{{ red \| rgba(0.2) }}` | `rgba(248, 164, 161, 0.2)` |
| `{{ red \| over(base, 0.2) }}` | red at 20% composited over base |

Names: any palette color, `<hue>_bright`, the interface aliases `accent`,
`accent_bright` and `selection`, `role.<name>`, `ansi.<0-15>` /
`ansi.<color>` / `ansi.bright_<color>`, and `meta.<key>`.
