#!/usr/bin/env python3
"""Fill src/theme.json with each accent from palette.json, and write the themes.

- color-schemes/: native .sublime-color-scheme files, which Package Control installs for Sublime Text
- themes/: the same themes as .tmTheme, for bat and delta (left out of the Sublime package, so it lists each theme once)
- delta/knurl.gitconfig: a delta feature per theme, with diff colors from the palette
"""
import json
import plistlib
import re
import uuid
from pathlib import Path

ROOT = Path(__file__).parent

# Backgrounds that code can sit on, and the least WCAG contrast every token must keep there.
BACKGROUNDS = {"background": 4.5, "lineHighlight": 4.5, "selection": 4}
# Rules in the signal colors mark whole lines or errors rather than tokens in code, so they may go a little lower.
SIGNALS = {"Invalid", "Diff added", "Diff removed", "Diff changed"}


def blend(hex_color, page):
    """The color seen when a hex, possibly with transparency, lies over the page."""
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in range(1, len(hex_color), 2)]
    alpha = channels.pop() if len(channels) == 4 else 1
    return [c * alpha + p * (1 - alpha) for c, p in zip(channels, page)]


def contrast(a, b):
    def luminance(rgb):
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def check(name, text, background, least, page="#000000"):
    page = blend(page, [0, 0, 0])
    ratio = contrast(blend(text, page), blend(background, page))
    if ratio < least:
        raise SystemExit(f"{name} is only {ratio:.2f}:1, below {least}")


def variants():
    """Every accent in light and dark: its name, accent, mode and colors."""
    palette = json.loads((ROOT / "palette.json").read_text())
    roles = json.loads((ROOT / "src/roles.json").read_text())
    for accent, modes in palette["accent"].items():
        for mode, shades in modes.items():
            colors = {f"gray-{step}": color["hex"] for step, color in palette["gray"].items()}
            colors |= {name: color["hex"] for name, color in shades.items()}
            colors |= {name: color[mode]["hex"] for name, color in palette["signal"].items()}
            colors["highlight"] = palette["highlight"][mode]["hex"]
            # A role names another color, or is a hex of its own.
            colors |= {role: colors.get(value, value) for role, value in roles[mode].items()}
            yield f"Knurl {accent.title()} {mode.title()}", accent, mode, colors


def mix(color, page, share):
    """Color laid over the page at share percent, as an opaque hex."""
    rgb, page = blend(color, [0, 0, 0]), blend(page, [0, 0, 0])
    return "#" + "".join(f"{round((c * share + p * (100 - share)) / 100 * 255):02x}" for c, p in zip(rgb, page))


def snake(key):
    return re.sub(r"[A-Z]", lambda match: "_" + match[0].lower(), key)


def native(name, mode, theme):
    """The theme as a .sublime-color-scheme: snake_case globals and flat rules."""
    rules = [{"name": rule["name"], "scope": rule["scope"]} | {snake(k): v for k, v in rule["settings"].items()} for rule in theme["rules"]]
    return {"name": name, "author": "campfireshuffle", "globals": {snake(k): v for k, v in theme["settings"].items()}, "rules": rules}


def delta(name, mode, colors):
    """A delta feature: bat's theme for syntax, and the palette's green and red behind added and removed lines."""
    page = colors["editor"]
    feature = name.lower().replace(" ", "-")
    added, removed = (mix(colors["green"], page, share) for share in (14, 30)), (mix(colors["red"], page, share) for share in (14, 30))
    (plus, plus_emph), (minus, minus_emph) = added, removed
    return (
        f'[delta "{feature}"]\n'
        f"    syntax-theme = {name}\n"
        f"    {mode} = true\n"
        f'    plus-style = syntax "{plus}"\n'
        f'    plus-emph-style = syntax "{plus_emph}"\n'
        f'    minus-style = syntax "{minus}"\n'
        f'    minus-emph-style = syntax "{minus_emph}"\n'
        f'    line-numbers-plus-style = "{colors["green"]}"\n'
        f'    line-numbers-minus-style = "{colors["red"]}"\n'
        f'    line-numbers-zero-style = "{colors["gutter"]}"\n'
    )


def fill(template, colors):
    return re.sub(r"\{([a-z0-9-]+)\}", lambda match: colors[match[1]], template)


template = (ROOT / "src/theme.json").read_text()
for folder in "themes", "color-schemes", "delta":
    (ROOT / folder).mkdir(exist_ok=True)
features = []
for name, _, mode, colors in variants():
    theme = json.loads(fill(template, colors))
    look = theme["settings"]
    page = look["background"]
    for rule in theme["rules"]:
        if "foreground" in rule["settings"]:
            for background, least in BACKGROUNDS.items():
                if rule["name"] in SIGNALS:
                    least = min(least, 3.5)
                check(f"{name}: {rule['name']} on {background}", rule["settings"]["foreground"], look[background], least, page)
    check(f"{name}: text", look["foreground"], page, 7)
    check(f"{name}: found text", look["findHighlightForeground"], look["findHighlight"], 4.5, page)
    plist = {
        "name": name,
        "author": "campfireshuffle",
        "semanticClass": f"theme.{mode}.knurl",
        "colorSpaceName": "sRGB",
        "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, f"https://github.com/knurl-theme/sublime#{name}")),
        "settings": [{"settings": look}, *theme["rules"]],
    }
    (ROOT / "themes" / f"{name}.tmTheme").write_bytes(plistlib.dumps(plist, sort_keys=False))
    (ROOT / "color-schemes" / f"{name}.sublime-color-scheme").write_text(json.dumps(native(name, mode, theme), indent="\t") + "\n")
    for share in 14, 30:  # added and removed lines must keep their code readable
        for signal in "green", "red":
            check(f"{name}: text on {signal} at {share}%", look["foreground"], mix(colors[signal], page, share), 4.5)
    features.append(delta(name, mode, colors))
    print(name)
(ROOT / "delta/knurl.gitconfig").write_text("# Knurl for delta. Include this file from ~/.gitconfig and choose a feature; see README.md.\n\n" + "\n".join(features))
