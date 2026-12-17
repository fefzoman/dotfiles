import json
import tempfile
import unittest
from pathlib import Path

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
                self.assertEqual(output, f"\033[90m{expected}\033[39m · Context: --")

    def test_warns_for_large_context_and_nearly_exhausted_quota(self) -> None:
        output = statusline.render(
            {
                "context_window": {"total_input_tokens": 130_240, "used_percentage": 65, "context_window_size": 200_000},
                "rate_limits": {
                    "five_hour": {"used_percentage": 90},
                    "seven_day": {"used_percentage": 40},
                },
                "prompt_cache": {"caching_observed": True, "warm": False},
            }
        )

        self.assertEqual(output, "Context: 130.2K/200K - 65%"
                         " · Limit: 5h \033[38;2;194;62;115m10%\033[39m, weekly \033[38;2;194;62;115m60%\033[39m · cache cold"
                         " · WARNING: run /compact before a long pause or quota reset")

    def test_sums_session_tokens_once_per_response(self) -> None:
        def reply(ident, fresh, cached, output):
            usage = {"input_tokens": fresh, "cache_creation_input_tokens": cached,
                     "cache_read_input_tokens": 50_000, "output_tokens": output}
            return json.dumps({"type": "assistant", "message": {"id": ident, "usage": usage}})

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "session.jsonl"
            self.assertEqual(statusline.render({"transcript_path": str(path)}), "Context: --")
            first = reply("a", 2, 1_000, 100)
            path.write_text("\n".join([first, first, reply("b", 2, 266, 25), '{"type": "assistant", "usage"']))
            self.assertEqual(statusline.render({"transcript_path": str(path)}),
                             "Context: -- · \033[90mIn: 1.3K\033[39m · \033[36mOut: 125\033[39m")

    def test_shows_cache_stats(self) -> None:
        cache = {"caching_observed": True, "warm": True, "hit_ratio": 0.912, "misses": 2, "recache_tokens_if_cold": 45_000}
        self.assertEqual(statusline.render({"prompt_cache": cache}), "Context: -- · cache warm 91% 2 miss 45k")
        cache.update(hit_ratio=None, recache_tokens_if_cold=None)
        self.assertEqual(statusline.render({"prompt_cache": cache}), "Context: -- · cache warm 2 miss")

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
