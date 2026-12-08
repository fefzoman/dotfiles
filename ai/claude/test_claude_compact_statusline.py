import re
import unittest

from ai.claude import claude_compact_statusline as statusline


class ClaudeCompactStatuslineTest(unittest.TestCase):
    def test_shows_current_model_and_effort(self):
        for model, effort, expected in (
            ({"display_name": "Opus", "id": "claude-opus-5-5"}, "high", "Opus/high"),
            ({"id": "claude-sonnet-5"}, "medium", "claude-sonnet-5/medium"),
            ({"display_name": "Opus"}, None, "Opus"),
            ({"display_name": "Opus"}, 0, "Opus/0"),
        ):
            with self.subTest(model=model, effort=effort):
                output = statusline.render({"model": model, "effort": {"level": effort}})
                plain = re.sub(r"\033\[[0-9;]*m", "", output)
                self.assertEqual(plain, expected + " | Context: --")

    def test_warns_for_large_context_and_nearly_exhausted_quota(self) -> None:
        output = statusline.render(
            {
                "context_window": {"total_input_tokens": 130_000, "used_percentage": 65,
                                   "current_usage": {"input_tokens": 800, "output_tokens": 125}},
                "rate_limits": {
                    "five_hour": {"used_percentage": 90},
                    "seven_day": {"used_percentage": 40},
                },
                "prompt_cache": {"caching_observed": True, "warm": False},
            }
        )

        plain = re.sub(r"\033\[[0-9;]*m", "", output)
        self.assertIn("Context: 130K - 65% | Last in (uncached): 800 | Last out: 125 | 5h 90% | 7d 40% | cache cold | WARNING", plain)
        self.assertIn(statusline.color("65%", "B3A93A"), output)
        self.assertIn(statusline.color("90%", "B04A30"), output)
        self.assertIn(statusline.color("cache cold", "4CBFD4"), output)
        self.assertTrue(output.startswith(statusline.BOLD))
        self.assertIn(statusline.RESET + " | " + statusline.color("WARNING", "D4CB24")[:-5], output)

    def test_shows_cache_stats(self) -> None:
        cache = {"caching_observed": True, "warm": True, "hit_ratio": 0.912, "misses": 2, "recache_tokens_if_cold": 45_000}
        plain = re.sub(r"\033\[[0-9;]*m", "", statusline.render({"prompt_cache": cache}))
        self.assertEqual(plain, "Context: -- | cache warm 91% 2 miss 45k")
        cache.update(hit_ratio=None, recache_tokens_if_cold=None)
        plain = re.sub(r"\033\[[0-9;]*m", "", statusline.render({"prompt_cache": cache}))
        self.assertEqual(plain, "Context: -- | cache warm 2 miss")

    def test_percent_colors(self) -> None:
        self.assertEqual(statusline.percent(39), statusline.color("39%", "3E8F4E"))
        self.assertEqual(statusline.percent(40), statusline.color("40%", "B3A93A"))
        self.assertEqual(statusline.percent(75), statusline.color("75%", "B3A93A"))
        self.assertEqual(statusline.percent(76), statusline.color("76%", "B04A30"))

    def test_does_not_warn_without_both_signals(self) -> None:
        self.assertNotIn(
            "WARNING",
            statusline.render(
                {
                    "context_window": {"total_input_tokens": 119_999, "used_percentage": 60},
                    "rate_limits": {"five_hour": {"used_percentage": 99}},
                }
            ),
        )
        self.assertNotIn(
            "WARNING",
            statusline.render(
                {
                    "context_window": {"total_input_tokens": 130_000, "used_percentage": 65},
                    "rate_limits": {},
                }
            ),
        )


if __name__ == "__main__":
    unittest.main()
