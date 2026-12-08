#!/usr/bin/env python3
"""Show Claude context, quota, cache state, and a proactive /compact warning."""

from __future__ import annotations

import json
import sys
from typing import Any

CONTEXT_THRESHOLD = 120_000
QUOTA_USED_THRESHOLD = 85.0
BOLD, RESET = "\033[1m", "\033[0m"


def color(text: str, hex_rgb: str) -> str:
    r, g, b = bytes.fromhex(hex_rgb)
    return f"\033[38;2;{r};{g};{b}m{text}\033[39m"


def percent(value: float) -> str:
    return color(f"{value:.0f}%", "3E8F4E" if value < 40 else "B3A93A" if value <= 75 else "B04A30")


def compact(count: int | float) -> str:
    for scale, suffix in ((1_000_000, "M"), (1_000, "K")):
        if count >= scale:
            return f"{count / scale:.1f}".removesuffix(".0") + suffix
    return str(count)


def render(data: dict[str, Any]) -> str:
    context = data.get("context_window", {})
    input_tokens = context.get("total_input_tokens")
    used = context.get("used_percentage")
    parts = [
        f"Context: {compact(input_tokens)} - {percent(used)}"
        if isinstance(used, int | float) and isinstance(input_tokens, int | float)
        else "Context: --"
    ]
    model = data.get("model", {})
    model_name = model.get("display_name") or model.get("id")
    effort = data.get("effort", {}).get("level")
    if model_name:
        parts.insert(0, f"{model_name}/{effort}" if effort is not None else model_name)

    usage = context.get("current_usage") or {}
    for key, label in (("input_tokens", "In"), ("output_tokens", "Out")):
        if isinstance(count := usage.get(key), int):
            parts.append(f"{label}: {compact(count)}")

    quota_used = []
    for label, key in (("5h", "five_hour"), ("7d", "seven_day")):
        value = data.get("rate_limits", {}).get(key, {}).get("used_percentage")
        if isinstance(value, int | float):
            quota_used.append(float(value))
            parts.append(f"{label} {percent(value)}")

    cache = data.get("prompt_cache", {})
    if cache.get("caching_observed"):
        stats = [color("cache warm", "E35812") if cache.get("warm") else color("cache cold", "4CBFD4")]
        if isinstance(hit := cache.get("hit_ratio"), int | float):
            stats.append(f"{hit * 100:.0f}%")
        if isinstance(misses := cache.get("misses"), int):
            stats.append(f"{misses} miss")
        if isinstance(size := cache.get("recache_tokens_if_cold"), int | float):
            stats.append(f"{size / 1000:.0f}k")
        parts.append(" ".join(stats))

    line = BOLD + " | ".join(parts) + RESET
    if (
        isinstance(input_tokens, int | float)
        and input_tokens >= CONTEXT_THRESHOLD
        and quota_used
        and max(quota_used) >= QUOTA_USED_THRESHOLD
    ):
        line += " | " + color("WARNING: run /compact before a long pause or quota reset", "D4CB24")
    return line


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return 0
    if isinstance(data, dict):
        print(render(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
