#!/usr/bin/env python3
"""Tracing build tool.

Reads src/palette.toml (OKLCH), resolves every color to sRGB, validates the
palette's guarantees and renders:

  palette.json            machine-readable palette (for other tools / ports)
  ports/<app>/...         one file per template in templates/

Usage:
  python3 scripts/build.py           regenerate palette.json and ports/
  python3 scripts/build.py --check   fail if generated files are stale (CI)
  python3 scripts/build.py --list    print the resolved palette

Only the Python 3.11+ standard library is required.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "palette.toml"
TEMPLATES = ROOT / "templates"
PORTS = ROOT / "ports"


# --------------------------------------------------------------------------
# Color math
# --------------------------------------------------------------------------


def _srgb_encode(x: float) -> float:
    return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055


def _srgb_decode(x: float) -> float:
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def oklch_to_linear_rgb(L: float, C: float, h: float) -> tuple[float, float, float]:
    a = C * math.cos(math.radians(h))
    b = C * math.sin(math.radians(h))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_**3, m_**3, s_**3
    return (
        +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def in_gamut(rgb: tuple[float, float, float], eps: float = 1e-6) -> bool:
    return all(-eps <= c <= 1 + eps for c in rgb)


def oklch_to_srgb(L: float, C: float, h: float) -> tuple[tuple[int, int, int], float]:
    """Convert to 8-bit sRGB, reducing chroma until the color is in gamut.

    Returns the color and the chroma actually used.
    """
    if not in_gamut(oklch_to_linear_rgb(L, C, h)):
        lo, hi = 0.0, C
        for _ in range(40):
            mid = (lo + hi) / 2
            if in_gamut(oklch_to_linear_rgb(L, mid, h)):
                lo = mid
            else:
                hi = mid
        C = lo
    lin = oklch_to_linear_rgb(L, C, h)
    rgb = tuple(round(min(1.0, max(0.0, _srgb_encode(max(0.0, c)))) * 255) for c in lin)
    return rgb, C  # type: ignore[return-value]


@dataclass(frozen=True)
class Color:
    r: int
    g: int
    b: int

    @property
    def hex(self) -> str:
        return f"#{self.r:02x}{self.g:02x}{self.b:02x}"

    def luminance(self) -> float:
        r, g, b = (_srgb_decode(c / 255) for c in (self.r, self.g, self.b))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    def contrast(self, other: "Color") -> float:
        a, b = sorted((self.luminance(), other.luminance()), reverse=True)
        return (a + 0.05) / (b + 0.05)

    def over(self, bg: "Color", alpha: float) -> "Color":
        """Composite self at `alpha` over `bg` (sRGB, like editors do)."""
        mix = lambda f, b: round(f * alpha + b * (1 - alpha))  # noqa: E731
        return Color(mix(self.r, bg.r), mix(self.g, bg.g), mix(self.b, bg.b))

    def __str__(self) -> str:
        return self.hex


# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------


@dataclass
class Palette:
    meta: dict
    colors: dict[str, Color]  # every named color, incl. <hue>_bright and ui aliases
    oklch: dict[str, tuple[float, float, float]]
    neutrals: list[str]
    hues: list[str]
    ansi: dict[str, Color]  # black, bright_black, ..., plus "0".."15"
    roles: dict[str, Color]
    spec: dict


_WARNED: set[str] = set()


def load_spec() -> dict:
    with SRC.open("rb") as f:
        return tomllib.load(f)


def build_palette(spec: dict) -> Palette:
    colors: dict[str, Color] = {}
    oklch: dict[str, tuple[float, float, float]] = {}

    neutrals = list(spec["neutrals"])
    for name, L in spec["neutrals"].items():
        (r, g, b), _ = oklch_to_srgb(L, 0.0, 0.0)
        colors[name] = Color(r, g, b)
        oklch[name] = (L, 0.0, 0.0)

    hs = spec["hues"]
    hues = list(hs["angles"])
    for name, h in hs["angles"].items():
        for suffix, L, C in (
            ("", hs["lightness"], hs["chroma"]),
            ("_bright", hs["bright_lightness"], hs["bright_chroma"]),
        ):
            (r, g, b), used = oklch_to_srgb(L, C, h)
            if used < C - 1e-3 and (name + suffix) not in _WARNED:
                _WARNED.add(name + suffix)
                print(f"warning: {name}{suffix} clipped to chroma {used:.3f}", file=sys.stderr)
            colors[name + suffix] = Color(r, g, b)
            oklch[name + suffix] = (L, round(used, 4), float(h))

    for alias, target in spec["ui"].items():
        colors[alias] = colors[target]
        oklch[alias] = oklch[target]

    ansi: dict[str, Color] = {}
    for i, (name, pair) in enumerate(spec["ansi"].items()):
        ansi[name] = colors[pair["normal"]]
        ansi["bright_" + name] = colors[pair["bright"]]
        ansi[str(i)] = colors[pair["normal"]]
        ansi[str(i + 8)] = colors[pair["bright"]]

    roles = {role: colors[target] for role, target in spec["roles"].items()}

    return Palette(spec["meta"], colors, oklch, neutrals, hues, ansi, roles, spec)


# --------------------------------------------------------------------------
# Guarantees
# --------------------------------------------------------------------------


def color_cast(p: Palette) -> float:
    """Distance of the hues' mean from neutral, in OKLab a/b units.

    0 means the hues cancel out: the palette as a whole leans toward no color.
    """
    a = b = 0.0
    for n in p.hues:
        _, C, h = p.oklch[n]
        a += C * math.cos(math.radians(h))
        b += C * math.sin(math.radians(h))
    return math.hypot(a, b) / len(p.hues)


def oklab_distance(p: Palette, n1: str, n2: str) -> float:
    """Euclidean distance between two palette colors in OKLab."""
    def lab(n: str) -> tuple[float, float, float]:
        L, C, h = p.oklch[n]
        return L, C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    return math.dist(lab(n1), lab(n2))


def run_checks(p: Palette) -> list[str]:
    c = p.spec["checks"]
    col = p.colors
    errors: list[str] = []

    def need(label: str, fg: Color, bg: Color, minimum: float) -> None:
        ratio = fg.contrast(bg)
        if ratio < minimum:
            errors.append(f"{label}: {ratio:.2f} < {minimum} ({fg} on {bg})")

    need("text on base", col["text"], col["base"], c["text_on_base"])
    need("text on mantle", col["text"], col["mantle"], c["text_on_mantle"])
    need("text on selection", col["text"], col["selection"], c["text_on_selection"])
    need("comment on base", col["overlay2"], col["base"], c["comment_on_base"])
    for name in p.hues:
        h = col[name]
        need(f"{name} on base", h, col["base"], c["hue_on_base"])
        need(f"{name} on selection", h, col["selection"], c["hue_on_selection"])
        need(f"base on {name}", col["base"], h, c["base_on_hue"])

    core = c["syntax_core"]
    for i, r1 in enumerate(core):
        for r2 in core[i + 1 :]:
            d = oklab_distance(p, p.spec["roles"][r1], p.spec["roles"][r2])
            if d < c["syntax_min_distance"]:
                errors.append(f"syntax roles {r1} and {r2} too similar: {d:.3f} < {c['syntax_min_distance']}")

    cast = color_cast(p)
    if cast > c["max_color_cast"]:
        errors.append(f"color cast: {cast:.4f} > {c['max_color_cast']} (hues are unbalanced)")
    for alias in p.spec["ui"]:
        if p.oklch[alias][1] > c["max_ui_chroma"]:
            errors.append(f"ui.{alias} must be achromatic (chroma {p.oklch[alias][1]})")
    return errors


# --------------------------------------------------------------------------
# Templating
#
#   {{ red }}                      -> #rrggbb
#   {{ role.keyword }}             -> semantic role
#   {{ ansi.bright_red }}          -> terminal color (also ansi.0 .. ansi.15)
#   {{ meta.name }}                -> metadata
#   {{ red | nohash }}             -> rrggbb
#   {{ red | rgb }}                -> r, g, b
#   {{ red | csv }}                -> r,g,b
#   {{ red | components }}         -> 0.9098, 0.6745, 0.6667 (sRGB floats)
#   {{ red | alpha(0.3) }}         -> #rrggbb4d
#   {{ red | over(base, 0.2) }}    -> red at 20% composited over base
#   {{ red | rgba(0.3) }}          -> rgba(r, g, b, 0.3)
#   {{ red | upper }}              -> uppercase hex
# --------------------------------------------------------------------------

TAG = re.compile(r"\{\{\s*(.+?)\s*\}\}")
FILTER = re.compile(r"^(\w+)(?:\((.*)\))?$")


class TemplateError(Exception):
    pass


def resolve(p: Palette, name: str):
    if name.startswith("role."):
        return p.roles[name[5:]]
    if name.startswith("ansi."):
        return p.ansi[name[5:]]
    if name.startswith("meta."):
        return p.meta[name[5:]]
    return p.colors[name]


def apply_filter(p: Palette, value, fname: str, args: list[str]):
    if fname == "hex":
        return value.hex
    if fname == "nohash":
        return str(value).lstrip("#")
    if fname == "upper":
        return str(value).upper()
    if fname == "rgb":
        return f"{value.r}, {value.g}, {value.b}"
    if fname == "csv":
        return f"{value.r},{value.g},{value.b}"
    if fname == "components":
        return ", ".join(f"{c / 255:.4f}" for c in (value.r, value.g, value.b))
    if fname == "alpha":
        return f"{value.hex}{round(float(args[0]) * 255):02x}"
    if fname == "rgba":
        return f"rgba({value.r}, {value.g}, {value.b}, {float(args[0]):g})"
    if fname == "over":
        return value.over(resolve(p, args[0]), float(args[1]))
    raise TemplateError(f"unknown filter {fname!r}")


def render(p: Palette, text: str, source: str) -> str:
    def sub(m: re.Match) -> str:
        expr, *filters = [part.strip() for part in m.group(1).split("|")]
        try:
            value = resolve(p, expr)
            for f in filters:
                fm = FILTER.match(f)
                if not fm:
                    raise TemplateError(f"bad filter {f!r}")
                args = [a.strip() for a in fm.group(2).split(",")] if fm.group(2) else []
                value = apply_filter(p, value, fm.group(1), args)
        except (KeyError, TemplateError, ValueError, IndexError) as e:
            raise SystemExit(f"error: {source}: cannot render {m.group(0)!r}: {e}")
        return str(value)

    return TAG.sub(sub, text)


# --------------------------------------------------------------------------
# Outputs
# --------------------------------------------------------------------------


def palette_json(p: Palette) -> str:
    def entry(name: str) -> dict:
        c = p.colors[name]
        L, C, h = p.oklch[name]
        return {"hex": c.hex, "rgb": [c.r, c.g, c.b], "oklch": [L, C, h]}

    data = {
        "name": p.meta["name"],
        "version": p.meta["version"],
        "neutrals": {n: entry(n) for n in p.neutrals},
        "hues": {n: entry(n) for n in p.hues},
        "bright": {n: entry(n + "_bright") for n in p.hues},
        "ui": p.spec["ui"],
        "ansi": {str(i): p.ansi[str(i)].hex for i in range(16)},
        "roles": p.spec["roles"],
    }
    return json.dumps(data, indent=2) + "\n"


def render_all(p: Palette) -> dict[Path, str]:
    """Return {path relative to ROOT: content} for every generated file."""
    out: dict[Path, str] = {Path("palette.json"): palette_json(p)}
    for tmpl in sorted(TEMPLATES.rglob("*.tmpl")):
        rel = tmpl.relative_to(TEMPLATES).with_suffix("")  # drop .tmpl
        out[PORTS.relative_to(ROOT) / rel] = render(p, tmpl.read_text(), str(tmpl.relative_to(ROOT)))
    return out


def print_palette(p: Palette) -> None:
    def swatch(c: Color) -> str:
        return f"\x1b[48;2;{c.r};{c.g};{c.b}m    \x1b[0m"

    base = p.colors["base"]
    print("\nneutrals")
    for n in p.neutrals:
        c = p.colors[n]
        print(f"  {swatch(c)} {n:<9} {c}  {c.contrast(base):5.2f}:1 on base")
    print("\nhues")
    for n in p.hues:
        c, b = p.colors[n], p.colors[n + "_bright"]
        print(f"  {swatch(c)} {n:<9} {c}  {swatch(b)} {b}  {c.contrast(base):5.2f}:1 on base")
    print(f"\ncolor cast: {color_cast(p):.4f}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="verify generated files are up to date")
    ap.add_argument("--list", action="store_true", help="print the resolved palette and exit")
    args = ap.parse_args()

    p = build_palette(load_spec())

    errors = run_checks(p)
    if errors:
        print("palette guarantees violated:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    if args.list:
        print_palette(p)
        return 0

    files = render_all(p)

    if args.check:
        stale = [
            str(rel) for rel, content in files.items()
            if not (ROOT / rel).is_file() or (ROOT / rel).read_text() != content
        ]
        if stale:
            print("stale generated files (run scripts/build.py):", file=sys.stderr)
            for s in stale:
                print(f"  - {s}", file=sys.stderr)
            return 1
        print(f"ok: {len(files)} files up to date, all guarantees hold")
        return 0

    for rel, content in files.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    print(f"built {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
