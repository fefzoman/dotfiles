#!/usr/bin/env python3
"""Show Claude context, quota, cache state, and a proactive /compact warning."""

from __future__ import annotations

import json
import sys
from typing import Any

CONTEXT_THRESHOLD = 120_000
QUOTA_USED_THRESHOLD = 85.0


def compact(count: int | float) -> str:
    for scale, suffix in ((1_000_000, "M"), (1_000, "K")):
        if count >= scale:
            return f"{count / scale:.1f}".removesuffix(".0") + suffix
    return str(count)


def render(data: dict[str, Any]) -> str:
    context = data.get("context_window", {})
    input_tokens = context.get("total_input_tokens")
    used = context.get("used_percentage")
    window = context.get("context_window_size")
    capacity = f"/{compact(window)}" if type(window) is int and window > 0 else ""
    parts = [
        f"Context: {compact(input_tokens)}{capacity} - {used:.0f}%"
        if isinstance(used, int | float) and isinstance(input_tokens, int | float)
        else "Context: --"
    ]
    model = data.get("model", {})
    model_name = model.get("display_name") or model.get("id")
    effort = data.get("effort", {}).get("level")
    if model_name:
        model_label = f"{model_name}/{effort}" if effort is not None else model_name
        parts.insert(0, f"\033[90m{model_label}\033[39m")

    usage = context.get("current_usage") or {}
    fresh = usage.get("input_tokens")
    if isinstance(fresh, int):
        # input_tokens omits newly cached input, which is nearly all of it.
        fresh += usage.get("cache_creation_input_tokens") or 0
    for count, label, color in ((fresh, "In", 90), (usage.get("output_tokens"), "Out", 36)):
        if isinstance(count, int):
            parts.append(f"\033[{color}m{label}: {compact(count)}\033[39m")

    quota_used, limits = [], []
    for label, key in (("5h", "five_hour"), ("weekly", "seven_day")):
        value = data.get("rate_limits", {}).get(key, {}).get("used_percentage")
        if isinstance(value, int | float):
            quota_used.append(float(value))
            remaining = min(100, max(0, 100 - value))
            limits.append(f"{label} \033[38;2;194;62;115m{remaining:.0f}%\033[39m")
    if limits:
        parts.append("Limit: " + ", ".join(limits))

    cache = data.get("prompt_cache", {})
    if cache.get("caching_observed"):
        stats = ["cache warm" if cache.get("warm") else "cache cold"]
        if isinstance(hit := cache.get("hit_ratio"), int | float):
            stats.append(f"{hit * 100:.0f}%")
        if isinstance(misses := cache.get("misses"), int):
            stats.append(f"{misses} miss")
        if isinstance(size := cache.get("recache_tokens_if_cold"), int | float):
            stats.append(f"{size / 1000:.0f}k")
        parts.append(" ".join(stats))

    if (
        isinstance(input_tokens, int | float)
        and input_tokens >= CONTEXT_THRESHOLD
        and quota_used
        and max(quota_used) >= QUOTA_USED_THRESHOLD
    ):
        parts.append("WARNING: run /compact before a long pause or quota reset")
    return " · ".join(parts)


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
