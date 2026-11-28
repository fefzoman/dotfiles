import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import evidence_engine as engine
import evidence_state


@unittest.skipUnless(shutil.which("git") and shutil.which("rg"), "Git and ripgrep required")
class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        self.home = Path(state.name)
        self.git("init", "-q")
        self.write("lib.py", "import math\n\ndef deco(fn):\n    return fn\n\n@deco\ndef target(value):\n    return math.ceil(value)\n")
        self.write("worker.py", "from lib import target\n\ndef worker():\n    return target(1.1)\n")
        self.write("test_lib.py", "import unittest\nfrom lib import target\n\nclass TestLib(unittest.TestCase):\n"
                   "    def test_target(self):\n        self.assertEqual(target(1.1), 2)\n")
        self.write("config.toml", 'handler = "target"\n')

    def git(self, *args):
        return subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args],
                              cwd=self.root, check=True, capture_output=True)

    def commit(self):
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "Fixture")

    def write(self, name, contents):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents)
        return path

    def command(self, *args, expected=0, extra_env=None):
        result = subprocess.run([sys.executable, engine.__file__, "--repo", str(self.root), "--json", *args],
                                env={**os.environ, "XDG_STATE_HOME": str(self.home), **(extra_env or {})},
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_checkout_doctor_finds_shared_retrieval_helpers(self):
        tools = self.command("doctor")["tools"]
        self.assertTrue(tools["lsp_helper"])
        self.assertTrue(tools["checkout_smart_read"])

    def test_composite_cli_gathers_current_definition_references_and_test_read_only(self):
        self.write("dispatch.py", "import lib\nname = 'target'\n\ndef dispatch(value):\n    return getattr(lib, name)(value)\n")
        before = {p.name: p.read_bytes() for p in self.root.glob("*") if p.is_file()}
        result = self.command("investigate", "--target", "target")
        self.assertEqual(result["schema_version"], 1)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["coverage"]["dynamic_references"], "unknown")
        rows = result["evidence"]
        self.assertEqual(rows[0]["snippet"], "@deco\ndef target(value):\n    return math.ceil(value)")
        self.assertTrue(any(row["kind"] == "caller" and row["path"] == "worker.py" for row in rows))
        self.assertTrue(any(row["kind"] == "test" and row["path"] == "test_lib.py" for row in rows))
        self.assertTrue(any(row["kind"] == "dependency" and row["snippet"] == "import math" for row in rows))
        self.assertTrue(any(row["kind"] == "config" and row["path"] == "config.toml" for row in rows))
        self.assertTrue(any(row["kind"] == "reference" and row["path"] == "dispatch.py" for row in rows))
        self.assertFalse(any(row["kind"] == "caller" and row["path"] == "dispatch.py" for row in rows))
        self.assertTrue(result["relationships"])
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.glob("*") if p.is_file()})

    def test_same_name_requires_disambiguation_and_file_line_resolves(self):
        self.write("other.py", "def target(value):\n    return value\n")
        result = self.command("locate", "--query", "target", "--view", "compact")
        self.assertEqual(result["status"], "needs_disambiguation")
        self.assertEqual([row["path"] for row in result["candidates"]], ["lib.py", "other.py"])
        resolved = self.command("locate", "--query", "lib.py:7")
        self.assertEqual(resolved["target"]["symbol"], "target")
        self.assertEqual(self.command("locate", "--query", "lib.py:0", expected=2)["status"], "invalid")

    def test_independent_scopes_keep_cross_directory_callers_and_expose_bounds(self):
        (self.root / "lib.py").unlink()
        self.write("definition/library.py", "def target(value):\n    return value\n")
        self.write("other/library.py", "def target(value):\n    return None\n")
        self.write("consumer/work.py", "from definition.library import target\nvalue = target(2)\n")
        self.write("tests/test_cross.py", "from definition.library import target\nassert target(2) == 2\n")
        self.write("runtime/hook.json", '{"entry": "library.py"}\n')
        self.write("runtime/dispatch.py", "from definition import library\nmethod = 'target'\ngetattr(library, method)(2)\n")
        self.write(".gitignore", "ignored/\n")
        self.write("ignored/hidden.py", "from definition.library import target\nvalue = target(5)\n")
        self.commit()
        self.git("update-index", "--add", "--cacheinfo", "160000," + self.git("rev-parse", "HEAD").stdout.decode().strip()
                 + ",nested")
        self.write("nested/inside.py", "from definition.library import target\nvalue = target(6)\n")
        args = ("investigate", "--target", "target", "--max-output-bytes", "30000")
        self.assertEqual(self.command(*args, "--profile", "unknown")["status"], "needs_disambiguation")
        result = self.command(*args, "--definition-scope", "definition")
        rows = {(row["path"], row["kind"]) for row in result["evidence"]}
        self.assertTrue({("consumer/work.py", "caller"), ("tests/test_cross.py", "test"),
                         ("runtime/hook.json", "config"), ("runtime/dispatch.py", "reference")} <= rows)
        self.assertFalse(any(path.startswith(("nested/", "ignored/")) for path, _ in rows))
        self.assertTrue(any("submodule" in gap for gap in result["gaps"]))
        self.assertEqual(result["settings"]["reference_scope"], ".")
        self.assertEqual(result["coverage"]["dynamic_references"], "unknown")
        legacy = self.command(*args, "--path", "definition")
        self.assertEqual(legacy["scope"], "definition")
        self.assertNotIn("settings", legacy)
        self.assertEqual(self.command("status", legacy["session_id"])["query"], ["target", "definition", 1])
        self.assertFalse(any(row["path"] == "consumer/work.py" for row in legacy["evidence"]))
        bounded = self.command(*args, "--definition-scope", "definition", "--reference-scope", "tests")
        self.assertEqual(bounded["settings"]["reference_scope"], "tests")
        self.assertTrue(any("bounded to tests" in gap for gap in bounded["gaps"]))
        self.assertFalse(any(row["path"] == "consumer/work.py" for row in bounded["evidence"]))
        self.assertEqual(self.command("expand", bounded["session_id"])["settings"], bounded["settings"])
        self.assertEqual(self.command("status", bounded["session_id"])["settings"], bounded["settings"])
        self.write("consumer/new.py", "from definition.library import target\nvalue = target(4)\n")
        self.assertEqual(self.command("evidence", result["session_id"], expected=3)["status"], "blocked")
        refreshed = self.command("expand", result["session_id"])
        self.assertTrue(any(row["path"] == "consumer/new.py" for row in refreshed["evidence"]))
        self.command(*args, "--path", "definition", "--reference-scope", "repository", expected=2)
        self.command(*args, "--reference-scope", "../", expected=2)
        self.command(*args, "--reference-scope", "worker.py", expected=2)

    def test_missing_semantic_tool_does_not_hide_text_fallback(self):
        with patch.object(engine.shutil, "which", return_value=None):
            result = engine.discover(self.root, "target", ".", True)
        self.assertTrue(any("Semantic references unavailable" in gap for gap in result["gaps"]))
        self.assertTrue(any(row["method"] == "rg+python-ast" for row in result["evidence"]))

    def test_missing_search_is_not_ordinary_negative_result(self):
        empty = self.write("empty/.keep", "").parent
        result = engine.Run(None, problem="unavailable: not found")
        with patch.object(engine, "run", return_value=result):
            report = engine.discover(self.root, "definitely_missing_12345", empty, False)
        self.assertEqual(report["status"], "blocked")
        self.assertIn("unavailable", report["runs"][0]["diagnostic"])
        compact = engine.project(report, "compact")
        self.assertTrue(any("unavailable" in gap for gap in compact["gaps"]))
        self.assertNotIn("runs", compact)

    def test_untrusted_source_path_is_rejected(self):
        outside = self.root.parent / "outside.py"
        (self.root / "escape.py").symlink_to(outside)
        self.assertEqual(self.command("locate", "--query", "escape.py", expected=2)["status"], "invalid")
        self.assertEqual(self.command("locate", "--query", "target", "--path", ".git", expected=2)["status"], "invalid")

    @unittest.skipUnless(shutil.which("ast-grep"), "ast-grep required")
    def test_structured_non_python_definition(self):
        self.write("main.c", "int compute(void) {\n    return 42;\n}\n")
        row = self.command("locate", "--query", "compute")["target"]
        self.assertEqual((row["method"], row["start_line"], row["end_line"]), ("ast-grep outline", 1, 3))

    def test_session_delta_replay_and_retrieval_under_small_budget(self):
        result = self.command("investigate", "--target", "target", "--max-output-bytes", "1")
        session = result["session_id"]
        self.assertEqual(result["evidence"], [])
        self.assertGreater(result["omitted_evidence_count"], 0)
        listing = self.command("evidence", session)
        stored = self.command("evidence", session, listing["references"][0]["id"])
        self.assertIn("@deco", stored["evidence"][0]["snippet"])
        single = self.command("evidence", session, listing["references"][0]["id"], "--lines", "7:7")
        self.assertEqual(single["evidence"][0]["snippet"], "def target(value):")
        first = self.command("expand", session)
        self.assertTrue(first["evidence"])
        repeated = self.command("expand", session)
        self.assertEqual(repeated["evidence"], [])
        replay = self.command("expand", session, "--replay", "--include", "definition")
        self.assertEqual([row["kind"] for row in replay["evidence"]], ["definition"])
        self.assertTrue(self.command("status", session)["fresh"])
        state_folder = self.home / "engineering-evidence" / session
        self.assertEqual(state_folder.stat().st_mode & 0o777, 0o700)
        state_file = state_folder / "state.json"
        self.assertEqual(state_file.stat().st_mode & 0o777, 0o600)
        self.assertNotIn('"snippet"', state_file.read_text())

    def test_views_keep_evidence_and_only_deliver_emitted_sources(self):
        args = ("investigate", "--target", "target", "--definition-scope", ".", "--max-output-bytes", "30000")
        full = self.command(*args)
        compact = self.command(*args, "--view", "compact")
        source = lambda result: {row["id"]: row["snippet"] for row in result["evidence"]}
        self.assertEqual(source(compact), source(full))
        self.assertEqual(compact["relationships"], full["relationships"])
        self.assertEqual(compact["gaps"], full["gaps"])
        self.assertLess(len(engine.encode(compact)), len(engine.encode(full)))
        self.assertNotIn("runs", compact)
        self.assertNotIn("elapsed_ms", full["runs"][0])
        self.assertNotIn("content_hash", compact["evidence"][0])
        session = compact["session_id"]
        self.assertEqual(self.command("expand", session, "--view", "full")["evidence"], [])
        replay = self.command("expand", session, "--view", "diagnostic", "--replay")
        self.assertEqual(source(replay), source(full))
        self.assertIn("elapsed_ms", replay["runs"][0])
        self.assertTrue(self.command("status", session, "--view", "diagnostic")["runs"])
        stored = self.command("evidence", session, compact["evidence"][0]["id"])
        self.assertIn("content_hash", stored["evidence"][0])
        omitted = self.command(*args, "--view", "compact", "--max-output-bytes", "1")
        self.assertEqual(omitted["evidence"], [])
        self.assertEqual(omitted["omitted_evidence_count"], len(full["evidence"]))
        self.assertEqual(omitted["relationships"], full["relationships"])
        self.assertFalse(self.command("status", omitted["session_id"])["coverage"]["truncated"])
        self.assertEqual(source(self.command("expand", omitted["session_id"])), source(full))

    def test_compact_oversized_definition_is_retrievable_by_range(self):
        self.write("large.py", "def big():\n    return '" + "z" * engine.TRANSPORT_LIMIT + "'\n")
        result = self.command("investigate", "--target", "large.py:1", "--view", "compact",
                              "--max-output-bytes", str(2 * engine.TRANSPORT_LIMIT))
        self.assertEqual(result["evidence"], [])
        self.assertEqual(result["omitted_evidence_count"], 1)
        session, ident = result["session_id"], result["omitted_evidence"][0]["id"]
        self.assertEqual(self.command("evidence", session)["references"][0]["id"], ident)
        self.assertEqual(self.command("evidence", session, ident, "--lines", "1:1")["evidence"][0]["snippet"], "def big():")

    def test_profiles_preserve_direct_evidence_and_allow_depth_override(self):
        self.write("service.py", "from worker import worker\n\ndef service():\n    return worker()\n")
        self.write("hook.json", '{"script": "lib.py"}\n')
        args = ("investigate", "--target", "target", "--definition-scope", ".", "--view", "compact")
        local = self.command(*args, "--profile", "local")
        self.assertEqual(local["settings"]["caller_depth"], 1)
        paths = {row["path"] for row in local["evidence"]}
        self.assertTrue({"worker.py", "test_lib.py", "config.toml"} <= paths)
        self.assertTrue({"service.py", "hook.json"}.isdisjoint(paths))
        self.assertTrue(any("Filename-only" in gap for gap in local["gaps"]))
        integration = self.command("expand", local["session_id"], "--profile", "integration")
        self.assertEqual(integration["settings"]["caller_depth"], 2)
        self.assertTrue({"service.py", "hook.json"} <= {row["path"] for row in integration["evidence"]})
        bounded = self.command(*args, "--profile", "shared", "--caller-depth", "1")
        self.assertEqual(bounded["settings"]["caller_depth"], 1)
        self.assertFalse(any(row["path"] == "service.py" for row in bounded["evidence"]))

    def test_new_reference_and_uncommitted_change_invalidate_previous_evidence(self):
        result = self.command("investigate", "--target", "target")
        session, original = result["session_id"], result["evidence"][0]["id"]
        self.write("new_area/fresh.py", "from lib import target\n\nvalue = target(3)\n")
        self.assertEqual(self.command("status", session)["status"], "stale")
        self.assertEqual(self.command("evidence", session, original, expected=3)["status"], "blocked")
        delta = self.command("expand", session)
        self.assertTrue(any(row["path"] == "new_area/fresh.py" for row in delta["evidence"]))
        self.assertFalse(any(row["id"] == original for row in delta["evidence"]))
        module = self.root / "lib.py"
        stamp = module.stat()
        module.write_text(module.read_text().replace("math.ceil", "math.sqrt"))
        os.utime(module, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        self.assertEqual(self.command("status", session)["status"], "stale")
        self.assertEqual(self.command("evidence", session, original, expected=3)["status"], "blocked")
        replay = self.command("expand", session, "--replay", "--include", "definition")
        self.assertIn("math.sqrt", replay["evidence"][0]["snippet"])
        self.assertNotIn("math.ceil", replay["evidence"][0]["snippet"])

    def test_overlapping_ranges_and_transitive_caller_are_preserved(self):
        self.write("service.py", "from worker import worker\n\ndef service():\n    return worker()\n")
        self.write("config.toml", 'handler = "target"\nschema = "target"\n')
        result = self.command("investigate", "--target", "target", "--caller-depth", "2",
                              "--max-output-bytes", "40000")
        rows = result["evidence"]
        self.assertTrue(any(row["kind"] == "caller" and row["path"] == "service.py" for row in rows))
        config = [row for row in rows if row["kind"] == "config"]
        self.assertEqual(len(config), 1)
        self.assertEqual(len(config[0]["additional_matches"]), 1)
        self.assertTrue(result["relationships"])

    def test_expiry_prunes_only_engine_owned_sessions(self):
        initial = self.command("investigate", "--target", "target")["session_id"]
        home = self.home / "engineering-evidence"
        session = home / initial
        note = home / "keep-me"
        note.write_text("not a session")
        expired = 1
        os.utime(session / "state.json", (expired, expired))
        os.utime(session, (expired, expired))
        self.command("investigate", "--target", "target")
        self.assertFalse(session.exists())
        self.assertTrue(note.exists())

    def test_impact_distinguishes_rename_delete_untracked_and_existing_edits(self):
        self.write("delete.txt", "delete\n")
        self.write("rename.txt", "rename\n")
        self.write("rename-dirty.txt", "working rename\n")
        self.commit()
        self.write("config.toml", 'handler = "target"\nmode = "existing"\n')
        self.write("preexisting.txt", "existing\n")
        session = self.command("investigate", "--target", "target")["session_id"]
        self.git("mv", "rename.txt", "renamed.txt")
        (self.root / "rename-dirty.txt").rename(self.root / "renamed-dirty.txt")
        (self.root / "delete.txt").unlink()
        self.write("new.txt", "new\n")
        self.write("config.toml", 'handler = "target"\nmode = "overlap"\n')
        result = self.command("impact", "--session", session)
        rows = {row["path"]: row for row in result["changes"]}
        self.assertEqual(rows["renamed.txt"]["from_path"], "rename.txt")
        self.assertTrue(rows["renamed.txt"]["staged"])
        self.assertEqual(rows["renamed-dirty.txt"]["from_path"], "rename-dirty.txt")
        self.assertTrue(rows["renamed-dirty.txt"]["unstaged"])
        self.assertEqual(rows["delete.txt"]["kind"], "deleted")
        self.assertEqual(rows["new.txt"]["kind"], "untracked")
        self.assertEqual(rows["config.toml"]["attribution"], "overlap")
        self.assertEqual(result["preexisting_unchanged"], ["preexisting.txt"])
        self.assertEqual((self.root / "preexisting.txt").read_text(), "existing\n")

    def policy(self, *, focus=None, broad=None, extra="", rule_checks=None):
        focus = focus or [sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_lib.py"]
        broad = broad or [sys.executable, "-m", "unittest", "discover", "-s", "."]
        return self.write("engine.toml", f"""schema_version = 1
[[checks]]
id = "focus"
argv = {json.dumps(focus)}
required = true
[[checks]]
id = "broad"
argv = {json.dumps(broad)}
required = true
[[rules]]
id = "lib"
paths = ["lib.py"]
checks = {json.dumps(rule_checks or ["focus"])}
[escalation]
shared_contract = ["broad"]
{extra}
""")

    def edited_session(self, suffix=" + 0", *, signature=False):
        self.commit()
        session = self.command("investigate", "--target", "target")["session_id"]
        file = self.root / "lib.py"
        text = file.read_text().replace("math.ceil(value)", "math.ceil(value)" + suffix)
        if signature:
            text = text.replace("target(value)", "target(value, optional=None)")
        self.write("lib.py", text)
        return session

    def test_local_impact_and_verification_snapshot(self):
        self.policy()
        session = self.edited_session()
        impact = self.command("impact", "--session", session)
        self.assertEqual(impact["changes"][0]["symbols"], ["target"])
        self.assertTrue(any(row["path"] == "test_lib.py" for row in impact["references"]))
        dry = self.command("verify", "--session", session, "--dry-run")
        self.assertEqual(dry["status"], "planned")
        self.assertEqual([row["id"] for row in dry["checks"]], ["focus"])
        blocked = self.command("verify", "--session", session, expected=3)
        self.assertEqual(blocked["checks"][0]["status"], "planned")
        self.assertFalse(list((self.home / "engineering-evidence" / session).glob("verify-*.log")))
        verified = self.command("verify", "--session", session, "--approve-policy", dry["policy_hash"])
        self.assertEqual(verified["status"], "verified")
        log = Path(verified["checks"][0]["raw_log"])
        self.assertIn("Ran 1 test", log.read_text())
        self.assertEqual(log.stat().st_mode & 0o777, 0o600)
        status = self.command("status", session)
        self.assertEqual(status["status"], "verified")
        self.assertFalse(status["fresh"])
        self.assertFalse(status["verification"]["stale"])
        self.assertTrue(self.command("expand", session, "--replay")["evidence"])
        self.assertTrue(self.command("status", session)["fresh"])
        self.write("worker.py", "from lib import target\nprint(target(1))\n")
        self.assertTrue(self.command("status", session)["verification"]["stale"])

    def test_shared_signature_expands_selection_and_preserves_failure(self):
        self.policy()
        session = self.edited_session(" + 1", signature=True)
        dry = self.command("verify", "--session", session, "--dry-run")
        self.assertEqual([row["id"] for row in dry["checks"]], ["focus", "broad"])
        self.assertIn("shared_contract", dry["escalations"])
        result = self.command("verify", "--session", session, "--approve-policy", dry["policy_hash"], expected=1)
        self.assertEqual([row["exit_code"] for row in result["checks"]], [1, 1])
        self.assertEqual(result["status"], "verification_failed")

    def test_keyword_only_change_updates_untracked_consumer_and_verifies_broadly(self):
        self.policy(extra='unknown_impact = ["broad"]')
        self.commit()
        consumer = self.write("consumer/probe.py", "from lib import target as alias\nassert alias(2) == 2\n")
        session = self.command("investigate", "--target", "target", "--profile", "shared")["session_id"]
        self.write("lib.py", (self.root / "lib.py").read_text().replace("def target(value)", "def target(*, value)"))
        for path, before, after in (
            (self.root / "worker.py", "target(1.1)", "target(value=1.1)"),
            (self.root / "test_lib.py", "target(1.1)", "target(value=1.1)"),
            (consumer, "alias(2)", "alias(value=2)"),
        ):
            path.write_text(path.read_text().replace(before, after))
        subprocess.run([sys.executable, "-B", "-m", "consumer.probe"], cwd=self.root, check=True)
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=all", "--", str(consumer)).stdout,
                         b"?? consumer/probe.py\n")
        dry = self.command("verify", "--session", session, "--dry-run")
        self.assertEqual([row["id"] for row in dry["checks"]], ["focus", "broad"])
        self.assertIn("shared_contract", dry["escalations"])
        self.assertTrue(any("overlap" in reason for reason in dry["escalations"]["unknown_impact"]))
        self.assertEqual(self.command("verify", "--session", session, "--approve-policy",
                                      dry["policy_hash"])["status"], "verified")

    def test_mandatory_checks_do_not_depend_on_a_path_rule(self):
        policy = self.policy()
        policy.write_text(policy.read_text().replace("schema_version = 1", 'schema_version = 1\nmandatory = ["broad"]'))
        session = self.edited_session()
        dry = self.command("verify", "--session", session, "--dry-run")
        broad = next(row for row in dry["checks"] if row["id"] == "broad")
        self.assertEqual(broad["reasons"], ["mandatory"])

    def test_missing_checks_and_empty_required_test_selection_block(self):
        file = self.policy(focus=[sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "nothing*.py"])
        session = self.edited_session()
        dry = self.command("verify", "--session", session, "--dry-run")
        result = self.command("verify", "--session", session, "--approve-policy", dry["policy_hash"], expected=3)
        self.assertEqual(result["checks"][0]["status"], "skipped")
        self.assertEqual(result["checks"][0]["gap"], "No tests collected.")
        old_hash = dry["policy_hash"]
        file.write_text(file.read_text().replace(sys.executable, "missing-engine-test-binary"))
        dry = self.command("verify", "--session", session, "--dry-run", expected=3)
        self.assertEqual(dry["checks"][0]["status"], "unavailable")
        self.assertNotEqual(dry["policy_hash"], old_hash)

    def test_policy_rejects_dangling_ids_and_blocks_unknown_impact(self):
        self.policy(rule_checks=["unlisted"])
        session = self.edited_session()
        self.assertEqual(self.command("verify", "--session", session, "--dry-run", expected=2)["status"], "invalid")
        self.policy()
        self.write("uncovered.txt", "no policy rule\n")
        plan = self.command("verify", "--session", session, "--dry-run", expected=3)
        self.assertTrue(any("unknown_impact" in gap for gap in plan["gaps"]))

    def test_changed_policy_cannot_run_with_previous_approval(self):
        self.policy()
        session = self.edited_session()
        dry = self.command("verify", "--session", session, "--dry-run")
        self.policy(focus=[sys.executable, "-c", "from pathlib import Path; Path('unexpected').touch()"])
        result = self.command("verify", "--session", session, "--approve-policy", dry["policy_hash"], expected=3)
        self.assertEqual(result["checks"][0]["status"], "planned")
        self.assertFalse((self.root / "unexpected").exists())

    def test_required_timeout_and_empty_argv_selection_are_not_success(self):
        policy = self.policy(focus=[sys.executable, "-c", "import time; time.sleep(20)"])
        policy.write_text(policy.read_text().replace('id = "focus"', 'id = "focus"\ntimeout_seconds = 1'))
        session = self.edited_session()
        dry = self.command("verify", "--session", session, "--dry-run")
        result = self.command("verify", "--session", session, "--approve-policy", dry["policy_hash"], expected=3)
        self.assertEqual(result["checks"][0]["status"], "timeout")
        self.policy(focus=[sys.executable, "-c", "raise SystemExit(90)", "{related_test_paths}"])
        (self.root / "test_lib.py").unlink()
        result = self.command("verify", "--session", session, "--dry-run", expected=3)
        self.assertEqual(result["checks"][0]["status"], "skipped")
        self.assertIn("Empty selection", result["checks"][0]["gap"])

    def checkpoint(self, session, stage, record=None, *, codes=(), options=(), expected=None):
        result = self.command("gate", session, stage, *options,
                              *(("--record", json.dumps(record)) if record is not None else ()),
                              expected=(3 if codes else 0) if expected is None else expected)
        blockers = [row["blocker"]["code"] for row in result.get("items", []) if "blocker" in row]
        self.assertEqual(blockers, list(codes), result)
        return result

    def assessment(self, collection, **updates):
        return {"kind": "bugfix", "objective": "Preserve rounding", "acceptance": ["Caller still rounds up"],
                "claim": "The rounding implementation is in target.", "coverage": "Reviewed worker, config and tests.",
                "evidence": [row["id"] for row in collection["evidence"] if row["kind"] == "definition"],
                "callers": [row["id"] for row in collection["evidence"] if row["kind"] in ("caller", "config")],
                "targets": ["lib.py"], "rationale": "Change the existing function only.",
                "preserves": "Call signature and callers", "verification": "Focused rounding check",
                "unresolved": [], **updates}

    def start_workflow(self, **updates):
        evidence = self.command("investigate", "--target", "target")
        session = evidence["session_id"]
        start = self.assessment(evidence, **updates)
        self.checkpoint(session, "pre-edit", start)
        return session, start

    def edit_target(self, expression):
        self.write("lib.py", (self.root / "lib.py").read_text().replace("math.ceil(value)", expression))

    def test_workflow_ready_resume_and_no_reexecution(self):
        self.policy()
        self.commit()
        session, _ = self.start_workflow()
        self.edit_target("math.ceil(value) + 0")
        review = {"scope": "Only target body changed", "verification": "Rounding regression", "findings": {}, "unresolved": []}
        self.checkpoint(session, "pre-verify", codes=("DIFF_REVIEW_REQUIRED",))
        dry = self.command("verify", "--session", session, "--dry-run")
        self.command("verify", "--session", session, "--approve-policy", dry["policy_hash"], expected=3)
        planned = self.checkpoint(session, "pre-verify", review)
        items = {row["summary"]: row["value"] for row in planned["items"]}
        self.assertEqual(items["policy_hash"], dry["policy_hash"])
        self.assertEqual(items["checks"]["argv"], dry["checks"][0]["argv"])
        self.assertTrue(items.keys().isdisjoint({"claim", "evidence", "scope"}))
        self.checkpoint(session, "complete", codes=("VERIFICATION_MISSING_OR_STALE",))
        verified = self.command("verify", "--session", session, "--approve-policy", items["policy_hash"])
        self.assertEqual(verified["checks"][0]["tests_run"], 1)
        self.checkpoint(session, "complete", codes=("ACCEPTANCE_MISSING",))
        final = {"acceptance": "Focused test exercises rounding", "limitations": ["External configuration not exercised"],
                 "unresolved": []}
        complete = self.checkpoint(session, "complete", final)
        self.assertEqual(complete, self.checkpoint(session, "complete"))
        self.checkpoint(session, "pre-verify", review)
        self.assertEqual(complete, self.checkpoint(session, "complete"))
        self.assertEqual(len(list((self.home / "engineering-evidence" / session).glob("verify-*.log"))), 1)
        changed_runtime = self.command("gate", session, "complete", expected=3, extra_env={"TZ": "UTC+11"})
        self.assertEqual(changed_runtime["items"][0]["blocker"]["code"], "PLAN_REVIEW_REQUIRED")
        self.edit_target("math.floor(value)")
        self.checkpoint(session, "complete", codes=("DIFF_REVIEW_REQUIRED",))
        self.checkpoint(session, "pre-verify", review)
        self.checkpoint(session, "complete", codes=("VERIFICATION_MISSING_OR_STALE",))
        self.command("verify", "--session", session, "--approve-policy", dry["policy_hash"], expected=1)
        self.checkpoint(session, "complete", codes=("REQUIRED_CHECK_NOT_PASSED",))

    def test_workflow_blocks_unreviewed_callers_stale_evidence_and_contradictions(self):
        self.commit()
        evidence = self.command("investigate", "--target", "target")
        session = evidence["session_id"]
        self.checkpoint(session, "pre-edit", self.assessment(evidence, callers=[]), codes=("CALLERS_UNREVIEWED",))
        unknown = self.checkpoint(session, "pre-edit", self.assessment(evidence, evidence=["foreign" * 300]),
                                  codes=("EVIDENCE_UNKNOWN", "SOURCE_MISSING"))
        self.assertTrue(unknown["items"][0]["blocker"]["truncated"])
        start = self.assessment(evidence)
        self.checkpoint(session, "pre-edit", start)
        self.write("dynamic.py", "from lib import target as alias\nalias(2)\n")
        self.checkpoint(session, "pre-edit", codes=("EVIDENCE_STALE",))
        replay = self.command("expand", session, "--replay")
        self.checkpoint(session, "pre-edit", self.assessment(replay, unresolved=["Alias semantics contradict diagnosis"]),
                        codes=("INVESTIGATION_OPEN",))
        self.checkpoint(session, "pre-verify", codes=("PRE_EDIT_REQUIRED",))

    def test_broader_verification_does_not_reopen_unchanged_caller_evidence(self):
        self.policy(extra='unknown_impact = ["broad"]')
        self.commit()
        session, _ = self.start_workflow(targets=["lib.py", "worker.py"])
        self.edit_target("math.ceil(value) + 0")
        review = {"scope": "Body-only fix", "verification": "Exercise the shared helper and caller",
                  "findings": {"risk:shared_contract": "Run broader checks for shared behavior."}, "unresolved": []}
        gated = self.checkpoint(session, "pre-verify", review, options=("--escalate", "shared_contract"))
        self.assertEqual({row["value"]["id"] for row in gated["items"] if row.get("summary") == "checks"}, {"focus", "broad"})
        self.write("worker.py", (self.root / "worker.py").read_text().replace("target(1.1)", "target(2.1)"))
        self.checkpoint(session, "pre-verify", review, codes=("DIAGNOSIS_REVIEW_REQUIRED",))

    def test_workflow_requires_pre_edit_baseline_and_fingerprinted_source(self):
        self.write(".gitignore", "ignored.py\n")
        self.write("ignored.py", "def hidden():\n    return 1\n")
        self.commit()
        ignored = self.command("investigate", "--target", "ignored.py:1")
        self.checkpoint(ignored["session_id"], "pre-edit", self.assessment(ignored),
                        codes=("EVIDENCE_UNTRACKED_INPUT", "SOURCE_MISSING"))
        original = self.command("investigate", "--target", "target")
        session = original["session_id"]
        self.edit_target("math.ceil(value) + 0")
        updated = self.command("expand", session, "--replay")
        self.checkpoint(session, "pre-edit", self.assessment(updated), codes=("BASELINE_CHANGED",))

    def test_workflow_read_only_and_unresolved_dynamic_coverage(self):
        self.write("solo.py", "def solo():\n    return 1\n")
        self.commit()
        evidence = self.command("investigate", "--target", "solo")
        session = evidence["session_id"]
        start = self.assessment(evidence, kind="read-only", callers=[], unresolved=["Dynamic dispatch not resolved"])
        for field in ("targets", "rationale", "preserves", "verification"):
            del start[field]
        self.checkpoint(session, "pre-edit", start, codes=("INVESTIGATION_OPEN",))
        start.update(coverage="No static consumers found; runtime wiring is outside this read-only source question.", unresolved=[])
        self.assertEqual(self.checkpoint(session, "pre-edit", start)["status"], "not_applicable")
        self.assertEqual(self.checkpoint(session, "pre-verify")["status"], "not_applicable")
        self.checkpoint(session, "complete", {"acceptance": "Source range answers the question.",
                                               "limitations": ["No runtime claim"], "unresolved": []})

    def test_workflow_scope_contract_and_dirty_baseline(self):
        self.policy(extra='unknown_impact = ["broad"]')
        self.commit()
        self.write("existing.txt", "user change")
        self.write("config.toml", 'handler = "target"\n# user change\n')
        self.git("add", "config.toml")
        session, _ = self.start_workflow(kind="feature")
        self.write("lib.py", (self.root / "lib.py").read_text().replace("target(value)", "target(value, option=None)"))
        self.write("helper.py", "def helper():\n    return 1\n")
        impact = self.command("impact", "--session", session)
        self.assertEqual(impact["preexisting_unchanged"], ["config.toml", "existing.txt"])
        review = {"scope": "Add optional contract and a helper", "verification": "Shared regression checks",
                  "findings": {}, "unresolved": []}
        self.checkpoint(session, "pre-verify", review, codes=("SCOPE_UNPLANNED", "DIAGNOSIS_REVIEW_REQUIRED",
                                                            "FINDING_UNREVIEWED", "FINDING_UNREVIEWED"))
        page = self.checkpoint(session, "pre-verify", options=("--max-output-bytes", "1"),
                               codes=("SCOPE_UNPLANNED",))
        self.assertGreater(page["omitted"], 0)
        self.assertEqual(page["next_offset"], 1)
        page = self.checkpoint(session, "pre-verify", options=("--offset", "1", "--max-output-bytes", "1"),
                               codes=("DIAGNOSIS_REVIEW_REQUIRED",))
        self.assertEqual(page["next_offset"], 2)
        self.assertIn("with expand", page["items"][0]["blocker"]["action"])
        replay = self.command("expand", session, "--replay")
        self.checkpoint(session, "pre-edit", self.assessment(replay, kind="feature", targets=["lib.py", "helper.py"]))
        review["findings"] = {"path:helper.py": "New independent responsibility not available in lib.",
                              "risk:shared_contract": "Consumers accept the new optional argument."}
        self.checkpoint(session, "pre-verify", review)
        self.assertIn("M  config.toml", self.git("status", "--porcelain").stdout.decode())
        self.assertEqual((self.root / "existing.txt").read_text(), "user change")

    def test_workflow_rejects_missing_or_skipped_checks_and_alternative_policy(self):
        self.policy(focus=[sys.executable, "-m", "unittest", "discover", "-p", "nothing*.py"])
        self.write("other.toml", (self.root / "engine.toml").read_text())
        self.commit()
        session, _ = self.start_workflow()
        self.edit_target("math.ceil(value) + 0")
        review = {"scope": "Only target body changed", "verification": "Rounding regression", "findings": {}, "unresolved": []}
        self.checkpoint(session, "pre-verify", review, options=("--policy", "other.toml"), expected=2)
        self.checkpoint(session, "pre-verify", review)
        dry = self.command("verify", "--session", session, "--dry-run")
        self.command("verify", "--session", session, "--approve-policy", dry["policy_hash"], expected=3)
        self.checkpoint(session, "complete", codes=("REQUIRED_CHECK_NOT_PASSED",))
        self.checkpoint(session, "pre-verify", review, options=("--escalate", "unknown_impact"),
                        codes=("FINDING_UNREVIEWED",))
        review["findings"]["risk:unknown_impact"] = "Require escalation for an external caller."
        self.checkpoint(session, "pre-verify", review, codes=("POLICY_COVERAGE_MISSING",))

    def test_workflow_blocks_unavailable_runner_or_policy(self):
        self.commit()
        session, _ = self.start_workflow()
        self.edit_target("math.ceil(value) + 0")
        review = {"scope": "Only target body changed", "verification": "Rounding regression", "findings": {}, "unresolved": []}
        self.checkpoint(session, "pre-verify", review, codes=("POLICY_UNAVAILABLE",))

        self.policy(focus=["missing-workflow-check"])
        self.commit()
        session, _ = self.start_workflow()
        self.edit_target("math.floor(value)")
        self.checkpoint(session, "pre-verify", review, codes=("CHECK_NOT_RUNNABLE",))
        self.checkpoint(session, "complete", codes=("CHECK_NOT_RUNNABLE",))


class RunTests(unittest.TestCase):
    def test_recognized_test_runners_do_not_pass_without_exercised_tests(self):
        pytest = [sys.executable, "-m", "pytest"]
        for argv, output, expected in (
            (pytest, b"===== 1 passed, 2 skipped in 0.12s =====\n", (3, 2, True)),
            (pytest, b"===== 2 skipped in 0.12s =====\n", (2, 2, False)),
            (pytest, b"===== 2 tests collected in 0.12s =====\n", (None, None, False)),
            ([sys.executable, "-m", "unittest"], b"", (None, None, False)),
            ([sys.executable, "-m", "unittest"], b"Ran 3 tests in 0.1s\n\nOK (skipped=3)\n", (3, 3, False)),
        ):
            with self.subTest(output=output):
                self.assertEqual(engine.evidence_verify.test_counts(argv, output), expected)

    def test_unsupported_python_fails_before_loading_engine_dependencies(self):
        result = subprocess.run(
            [sys.executable, "-c", "import runpy, sys; sys.version_info = (3, 9); runpy.run_path(sys.argv[1])",
             engine.__file__], capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("requires Python 3.11+", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_delta_tracks_changed_provenance_not_transient_run_ids(self):
        evidence = {"id": "e1", "method": "rg", "raw_ref": "a1-run-1"}
        latest = {**evidence, "raw_ref": "a2-run-1"}
        self.assertEqual(engine.evidence_version(evidence, []), engine.evidence_version(latest, []))
        self.assertNotEqual(engine.evidence_version(evidence, []),
                            engine.evidence_version({**latest, "method": "lsp"}, []))
        self.assertNotEqual(engine.evidence_version(evidence, []),
                            engine.evidence_version(latest, [{"source": "e1", "target": "e2", "kind": "calls"}]))

    def test_original_status_and_capture_limit(self):
        result = engine.run([sys.executable, "-c", "print('abcdefgh'); raise SystemExit(7)"], Path.cwd(), limit=4)
        self.assertEqual((result.code, result.stdout, result.clipped), (7, b"abcd", True))

    def test_timeout_is_not_success(self):
        result = engine.run([sys.executable, "-c", "import time; time.sleep(30)"], Path.cwd(), timeout=.1)
        self.assertIn("timed out", result.problem)
        self.assertNotEqual(result.code, 0)
