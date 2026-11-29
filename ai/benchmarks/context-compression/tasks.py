MODULE = "ai/smart-read/smart_read.py"
FIXTURE = "navigation_fixture.py"
TARGET = '''        @identity(
            "é",
        )
        def resolve(
            self, value: str,
        ) -> str:
            """Preserve the original source."""
            # The empty value is valid here.
            return value
'''
SOURCE = ("def identity(_):\n    return lambda fn: fn\n\n"
          "class Other:\n    def resolve(self):\n        return 'other'\n\n"
          + "".join(f"def helper_{i}():\n    return {i}\n\n" for i in range(175))
          + "class Outer:\n    class Inner:\n" + TARGET
          + "\ndef oversized(last=False):\n" + "    last = not last\n" * 162
          + "    return last\n")

PROMPTS = {
    "decorated": f"In {FIXTURE}, give the full definition of Outer.Inner.resolve in a fenced code block, "
                 "including decorators, indentation and comments. Identify the other resolve definition "
                 "by qualified name so a reader won't confuse them. Do not edit files.",
    "oversized": f"In {FIXTURE}, give the line range of oversized (inclusive), explain what its "
                 "body does and quote its final line. Read the full definition. Do not edit files.",
    "small": "Read ai/AGENTS.md. Which two clients must a feature in ai/ support? Do not edit files.",
    "cache": f"In {MODULE}, make sql_parser fall back to (None, 'sql-regex-v1') if loading the optional "
             "SQL parser raises RecursionError. Preserve the cache and all existing fallback behavior. "
             "Run the existing smart-read unittest matching absent_or_disabled_parser and report the result.",
    "guard": f"In {MODULE}, make read_current reject a negative header before opening the file. "
             "Preserve the semantics of zero, positive and unspecified lengths and all existing file "
             "safety checks. Run the existing smart-read unittest matching "
             "refresh_indexes_new_files_and_removes_deleted and report the result.",
}

CHECKS = {"cache": "absent_or_disabled_parser", "guard": "refresh_indexes_new_files_and_removes_deleted"}

ORACLES = {
    "cache": """
from unittest.mock import patch
def load(name, *args, **kwargs):
    if name == "tree_sitter":
        raise RecursionError("fixture")
    return original(name, *args, **kwargs)
original = __import__
with patch("builtins.__import__", side_effect=load) as imports:
    assert sr.sql_parser() == sr.sql_parser() == (None, "sql-regex-v1")
    assert imports.call_count == 1
""",
    "guard": """
from pathlib import Path
from unittest.mock import patch
root = Path.cwd()
path = root / "navigation_fixture.py"
signature = sr.file_signature(path.stat())
assert sr.read_current(path, root, signature, header=0) == b""
assert sr.read_current(path, root, signature, header=3) == b"def"
assert sr.read_current(path, root, signature) == path.read_bytes()
assert sr.read_current(path, root, "") is None
with patch("builtins.open", side_effect=AssertionError("opened with negative header")):
    assert sr.read_current(path, root, signature, header=-1) is None
""",
}


def answer_ok(task: str, answer: str) -> bool:
    if task == "decorated":
        return TARGET in answer and "Other.resolve" in answer
    if task == "oversized":
        first = SOURCE[:SOURCE.index("def oversized")].count("\n") + 1
        return (str(first) in answer and str(first + 163) in answer and "return last" in answer
                and any(word in answer.lower() for word in ("flip", "toggl", "negat", "not last", "invert")))
    if task == "small":
        return "Codex" in answer and "Claude" in answer
    return True
