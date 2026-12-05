# Contributing

## Adding a port

1. Create `templates/<app>/<output path>.tmpl`. The output path inside
   `ports/<app>/` mirrors the template path without `.tmpl`.
2. Follow [docs/style-guide.md](docs/style-guide.md). Prefer `{{ role.* }}`
   over raw color names. Interface chrome uses neutrals and `{{ accent }}`
   only, never a hue.
3. Start the file with a comment naming Tracing, the version and install steps,
   if the format allows comments.
4. Run `python3 scripts/build.py` and commit both the template and the
   generated files.
5. Add a row to the Ports table in the README.

## Changing the palette

Edit `src/palette.toml`, run the build, and update the tables in the README.
The build refuses changes that break a contrast guarantee. Any change to a
threshold in `[checks]` needs a reason in the pull request.

## Conventions

- A port only sets colors. Do not touch keybindings, fonts, padding or
  other unrelated settings. The one exception is background opacity in
  terminal ports, which is set to 100% for OLED.

- Generated files are committed so users can install without building.
  CI runs `scripts/build.py --check` to keep them in sync.
- Folder and file names are lower-kebab-case, except when the app requires
  otherwise (kitty's `Tracing.conf`).
