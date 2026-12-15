"""Versioned publication profiles; house recommendations are not venue certification."""
import json
import math
import re
from importlib.resources import files

PROFILES = {
    "default": {"font": "Times New Roman", "minimum_pt": 8, "maximum_pt": None, "source": "Project recommendation"},
    "nature": {"font": "Arial", "minimum_pt": 5, "maximum_pt": 7, "source": "https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/"},
    "ml": {"font": "Times New Roman", "minimum_pt": 8, "maximum_pt": None, "source": "https://icml.cc/Conferences/2024/AccessiblePapersAndTalks"},
    "ieee": {"font": "Times New Roman", "minimum_pt": 8, "maximum_pt": None, "source": "https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/"},
}
# Only the Nature range is a venue-specific standard-label range.
# Other numeric floors are configurable project recommendations.
PALETTE_REGISTRY = json.loads(files("paperfig").joinpath("palettes.json").read_text(encoding="utf-8"))
FAMILIES = PALETTE_REGISTRY["families"]
PALETTES = PALETTE_REGISTRY["compiler_palettes"]

def luminance(color):
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
        raise ValueError(f"invalid color: {color}")
    rgb = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return sum(a*b for a,b in zip(linear, (0.2126, 0.7152, 0.0722)))

def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def palette_roles(palette):
    """Resolve a preset with optional explicit role=family overrides."""
    name, sep, overrides = palette.partition(":")
    if name not in PALETTES:
        raise ValueError("unknown palette preset")
    roles = dict(PALETTES[name])
    if sep:
        seen = set()
        for part in overrides.split(","):
            role, eq, family = part.partition("=")
            if not eq or role not in {"input", "process", "contribution", "decision", "output", "store"} or family not in FAMILIES or role in seen:
                raise ValueError("invalid or duplicate palette override: " + part)
            seen.add(role)
            roles[role] = family
    return roles

def options(profile="default", palette="classic", minimum_pt=None):
    if profile not in PROFILES:
        raise ValueError("unknown publication profile")
    palette_roles(palette)
    result = dict(PROFILES[profile], profile=profile, palette=palette)
    if minimum_pt is not None:
        if not math.isfinite(minimum_pt) or minimum_pt <= 0:
            raise ValueError("minimum font size must be positive and finite")
        if result["maximum_pt"] is not None and not result["minimum_pt"] <= minimum_pt <= result["maximum_pt"]:
            raise ValueError("minimum outside profile label range")
        result["minimum_pt"] = minimum_pt
    return result

def node_colors(role, palette):
    return FAMILIES[palette_roles(palette).get(role, "neutral")]
