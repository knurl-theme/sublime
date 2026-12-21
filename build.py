#!/usr/bin/env python3
"""Fill src/theme.json with each accent from palette.json, and write the TextMate themes."""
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


def fill(template, colors):
    return re.sub(r"\{([a-z0-9-]+)\}", lambda match: colors[match[1]], template)


template = (ROOT / "src/theme.json").read_text()
(ROOT / "themes").mkdir(exist_ok=True)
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
    print(name)
