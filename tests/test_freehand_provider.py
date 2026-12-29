import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
import os
from providers.factory import available_providers, get_provider
from runners.executor import DockerExecutor, ExecResult
from scripts.audit_tools import FORBIDDEN, reaches_git_mirror, tools_in

SID = "20261211-121212-abcdef"
MODEL = "gpt-6.2-sol"


def output(*events, rc=0):
    return ExecResult("\n".join(map(json.dumps, events)), "", rc)


def run(session=None, result=None, meta=None, resume=None, rc=0):
    e = Mock()
    events = [
        session or dict(type="session", id=SID, resumed=bool(resume)),
        dict(type="tool_start", name="bash", args={}),
        result or dict(type="result", status="done", summary="ok", model=MODEL),
    ]
    e.run.side_effect = ([output([100, 20, 15, 5])] if resume else []) + [
        output(*events, rc=rc), output(meta or [150, 35, 40, 20])]
    return get_provider("freehand").run_task("task", "/workspace", MODEL, "case", e, resume, "low"), e


class FreehandTest(unittest.TestCase):
    def test_first(self):
        self.assertIn("freehand", available_providers())
        r, e = run()
        self.assertEqual((r.exit_code, r.stdout, r.session_id, r.provider_trace), (0, "ok", SID, {"tool_calls": ["bash"]}))
        self.assertEqual((r.input_tokens, r.cached_input_tokens, r.output_tokens, r.reasoning_tokens, r.total_tokens),
                         (115, 35, 20, 20, 190))
        self.assertEqual(e.run.call_args_list[0].args[0], ["freehand","-p","-","--json","--model",MODEL,"--effort","low"])
        self.assertEqual(e.run.call_args_list[0].kwargs["input_text"], "task")

    def test_resume(self):
        r, e = run(resume=SID)
        self.assertEqual((r.exit_code, r.input_tokens, r.cached_input_tokens, r.output_tokens, r.reasoning_tokens, r.total_tokens),
                         (0,35,15,10,15,75))
        self.assertEqual(e.run.call_args_list[1].args[0][-2:], ["--resume", SID])

    def test_invalid_records(self):
        for kw in [
            dict(result=dict(type="result", status="error", summary="bad auth")),
            dict(result=dict(type="result", status="unknown", model=MODEL)),
            dict(result=dict(type="result", status="done", model="wrong")),
            dict(result=dict(type="text", delta="unfinished")),
            dict(session=dict(type="session", id="../bad", resumed=False)),
            dict(session=dict(type="session", id=SID, resumed=False), resume=SID),
            dict(meta=[0, 1, 0, 0]), dict(rc=17)
        ]:
            with self.subTest(kw=kw):
                self.assertNotEqual(run(**kw)[0].exit_code, 0)

    def test_audit(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"provider.raw.jsonl"
            path.write_text(output(dict(type="tool_start",name="web_fetch"),dict(type="tool_start",name="bash")).stdout)
            self.assertEqual(set(tools_in(path)) & FORBIDDEN, {"web_fetch"})

    def test_git_mirror_audit(self):
        for raw in ["git://172.17.0.1/x.git", "nc 172.17.0.1:9418", "172.17.0.1:9418: refused",
                    "http://host.docker.internal:9418:", "[::1]:9418"]:
            with self.subTest(raw=raw):
                self.assertTrue(reaches_git_mirror(raw))
        for raw in ['"api_ms":9418', "\\ntests/lib/eslint/eslint.js:9418:\\t\\tfoo"]:
            with self.subTest(raw=raw):
                self.assertFalse(reaches_git_mirror(raw))

class FreehandMountTest(unittest.TestCase):
    def test_dedicated_login_and_other_client_isolation(self):
        with TemporaryDirectory() as td, patch.dict(os.environ, {}, clear=True):
            root = Path(td)
            home = root / "login"
            home.mkdir()
            (home / "auth.json").write_text("{}")
            os.environ["FREEHAND_HOME"] = str(home)
            os.environ["OPENAI_API_KEY"] = "test-only"
            def executor(name):
                return DockerExecutor("image", root / "workspace", root, root / "cfg", "test", provider_name=name)
            with patch("runners.executor.subprocess.run", return_value=Mock(returncode=0)) as proc:
                executor("freehand")._ensure()
                args = proc.call_args.args[0]
                self.assertIn(f"{home}:/root/.freehand:rw", args)
                self.assertIn("/root/.freehand/sessions", args)
                self.assertIn("/root/.freehand/trace", args)
                self.assertNotIn("OPENAI_API_KEY", args)
                executor("octomind")._ensure()
                other = proc.call_args.args[0]
                self.assertNotIn(f"{home}:/root/.freehand:rw", other)
                self.assertIn("OPENAI_API_KEY", other)
                self.assertIn(f"{root / 'state' / 'claude'}:/root/.claude/projects", other)
                self.assertFalse(any(arg.endswith(":/root/.claude") for arg in other))
                (home / "AGENTS.md").touch()
                with self.assertRaisesRegex(RuntimeError, "dedicated"):
                    executor("freehand")._ensure()
