from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from runners.executor import DockerExecutor, codex_chatgpt_login_file, pi_chatgpt_login_dir

run = subprocess.run


class ChatGPTMountTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.pi_login = self.home / ".pi" / "octobench"
        self.pi_login.mkdir(mode=0o700, parents=True)
        self.pi_auth = self.pi_login / "auth.json"
        self.pi_auth.touch(mode=0o600)
        self.oauth = {"type": "oauth", "access": "fake", "refresh": "fake", "expires": 1}
        self.pi_auth.write_text(json.dumps({"openai-codex": self.oauth}), encoding="utf-8")
        for path in (
            ".codex/auth.json",
            ".claude/.credentials.json",
            ".config/octolib/chatgpt/auth.json",
            ".pi/agent/auth.json",
            ".pi/agent/extensions/user.js",
            ".pi/agent/sessions/old.jsonl",
            "codex-profiles/openrouter.config.toml",
        ):
            host_file = self.home / path
            host_file.parent.mkdir(parents=True, exist_ok=True)
            host_file.touch()
        self.codex_auth = self.home / ".codex/auth.json"
        self.codex_auth.chmod(0o600)
        self.codex_runtime = self.codex_auth.parent / ".octobench-active/home"
        self.codex_auth.write_text(json.dumps({
            "auth_mode": "chatgpt",
            "OPENAI_API_KEY": None,
            "tokens": {"access_token": "fake", "refresh_token": "fake"},
        }), encoding="utf-8")
        self.octomind_auth = self.home / ".config/octolib/chatgpt/auth.json"
        self.octomind_auth.write_text("{}", encoding="utf-8")
        self.tap = self.home / "tap"
        self.tap.mkdir()
        self.env = patch.dict(os.environ, {
            "HOME": str(self.home),
            "OCTOMIND_TAP_CACHE": str(self.tap),
            "CODEX_PROFILES_DIR": str(self.home / "codex-profiles"),
            "OPENAI_API_KEY": "fake",
            "OPENROUTER_API_KEY": "fake",
            "ANTHROPIC_API_KEY": "fake",
            "OCTOHUB_API_KEY": "fake",
            "REFLECTION_API_KEY": "fake",
            "ISOQUANT_API_KEY": "fake",
            "TYPESAFE_API_KEY": "fake",
        }, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)

    def executor(self, provider: str) -> DockerExecutor:
        return DockerExecutor(
            "image", self.home / "work/workspace", self.home, self.home / "cfg", "test",
            provider_name=provider,
        )

    @patch("runners.executor.subprocess.run", return_value=Mock(returncode=0))
    def test_pi_mounts_refreshable_oauth_and_run_local_sessions(self, proc: Mock) -> None:
        os.environ["OCTOBENCH_CHATGPT_CLIENT"] = "pi"
        executor = self.executor("pi")
        executor._ensure()
        executor._ensure()
        launch, link = [call.args[0] for call in proc.call_args_list]
        self.assertIn(f"{self.pi_login}:/octobench-pi-login:rw", launch)
        self.assertIn(f"{self.home}/work/state/pi:/root/.pi/agent/sessions", launch)
        self.assertTrue(any(arg.endswith(
            "/configs/pi/models.json:/root/.pi/agent/models.json:ro"
        ) for arg in launch))
        self.assertEqual(link, [
            "docker", "exec", "test", "ln", "-s",
            "/octobench-pi-login/auth.json", "/root/.pi/agent/auth.json",
        ])
        for unrelated in (
            "OPENAI_API_KEY", "OPENROUTER_API_KEY", "/root/.codex/auth.json",
            "/root/.claude/.credentials.json", "/root/.config/octolib/chatgpt",
            "/.pi/agent:", str(self.tap),
        ):
            self.assertFalse(any(unrelated in arg for arg in launch), unrelated)

    @patch("runners.executor.subprocess.run", return_value=Mock(returncode=0))
    def test_codex_chatgpt_and_other_routes_remain_distinct(self, proc: Mock) -> None:
        os.environ["OCTOBENCH_CHATGPT_CLIENT"] = "codex"
        original_inode = self.codex_auth.stat().st_ino
        proc.side_effect = lambda cmd, **kwargs: Mock(returncode=0) if cmd[0] == "docker" else run(cmd, **kwargs)
        executor = self.executor("codex")
        executor._ensure()
        chatgpt = next(call.args[0] for call in proc.call_args_list if call.args[0][:2] == ["docker", "run"])
        codex_auth = f"{self.home}/.codex/auth.json:/root/.codex/auth.json:rw"
        self.assertIn(f"{self.codex_runtime}:/root/.codex:rw", chatgpt)
        self.assertIn(f"{self.codex_runtime}/config.toml:/root/.codex/config.toml:ro", chatgpt)
        self.assertNotIn(f"{self.codex_auth.parent}:/root/.codex:rw", chatgpt)
        self.assertNotIn(codex_auth, chatgpt)
        self.assertIn(f"{self.home}/work/state/codex:/root/.codex/sessions", chatgpt)
        self.assertEqual({p.name for p in self.codex_runtime.iterdir()}, {"auth.json", "config.toml"})
        self.assertFalse(self.codex_auth.exists())
        self.assertEqual((self.codex_runtime / "auth.json").stat().st_ino, original_inode)
        (self.codex_runtime / "config.toml").unlink()  # offline settle is mocked
        executor.close()
        self.assertEqual(self.codex_auth.stat().st_ino, original_inode)
        self.assertFalse(self.codex_runtime.parent.exists())
        for unrelated in (
            "OPENAI_API_KEY", "OPENROUTER_API_KEY", "openrouter.config.toml",
            "/root/.claude/.credentials.json", "/root/.config/octolib/chatgpt",
            str(self.pi_login), str(self.tap),
        ):
            self.assertFalse(any(unrelated in arg for arg in chatgpt), unrelated)
        del os.environ["OCTOBENCH_CHATGPT_CLIENT"]
        self.executor("codex")._ensure()
        api = proc.call_args.args[0]
        self.assertIn("OPENAI_API_KEY", api)
        self.assertIn("OPENROUTER_API_KEY", api)
        self.assertIn(codex_auth, api)
        self.assertNotIn(f"{self.codex_runtime}:/root/.codex:rw", api)
        self.assertIn(f"{self.tap}:{DockerExecutor.TAP}:ro", api)
        self.assertNotIn(f"{self.pi_login}:/octobench-pi-login:rw", api)

    @patch("runners.executor.subprocess.run", return_value=Mock(returncode=0))
    def test_octomind_keeps_only_its_login_and_auxiliary_keys(self, proc: Mock) -> None:
        os.environ["OCTOBENCH_CHATGPT_CLIENT"] = "octomind"
        self.executor("octomind")._ensure()
        launch = proc.call_args.args[0]
        self.assertIn(f"{self.octomind_auth.parent}:/root/.config/octolib/chatgpt:rw", launch)
        self.assertIn(f"{self.tap}:{DockerExecutor.TAP}:ro", launch)
        self.assertEqual(
            {arg for arg in launch if arg.endswith("_API_KEY")},
            {"ISOQUANT_API_KEY", "TYPESAFE_API_KEY"},
        )
        for unrelated in (
            "/root/.codex/auth.json", "/root/.claude/.credentials.json",
            "openrouter.config.toml", str(self.pi_login),
        ):
            self.assertFalse(any(unrelated in arg for arg in launch), unrelated)

    @patch("runners.executor.subprocess.run")
    def test_missing_login_fails_before_docker_even_with_api_key(self, proc: Mock) -> None:
        proc.side_effect = run
        for provider, path in (
            ("codex", self.codex_auth), ("octomind", self.octomind_auth), ("pi", self.pi_auth),
        ):
            with self.subTest(provider=provider):
                os.environ["OCTOBENCH_CHATGPT_CLIENT"] = provider
                path.unlink()
                with self.assertRaisesRegex(RuntimeError, "ChatGPT login"):
                    self.executor(provider)._ensure()
        proc.assert_not_called()

    def test_codex_rejects_mixed_credentials(self) -> None:
        self.assertEqual(codex_chatgpt_login_file(), self.codex_auth)
        login = json.loads(self.codex_auth.read_text(encoding="utf-8"))
        login["OPENAI_API_KEY"] = "fake-api-key"
        self.codex_auth.write_text(json.dumps(login), encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "OAuth-only ChatGPT login"):
            codex_chatgpt_login_file()

    @patch("runners.executor.subprocess.run")
    def test_codex_closes_container_when_root_auth_check_fails(self, proc: Mock) -> None:
        os.environ["OCTOBENCH_CHATGPT_CLIENT"] = "codex"

        def subprocess_result(cmd, **kwargs):
            if cmd[0] != "docker":
                return run(cmd, **kwargs)
            if cmd[1] == "exec":
                (self.codex_runtime / "config.toml").unlink()  # offline settle is mocked
                return Mock(returncode=1)
            return Mock(returncode=0)

        proc.side_effect = subprocess_result
        with self.assertRaisesRegex(RuntimeError, "OAuth-only ChatGPT login"):
            self.executor("codex")._ensure()
        self.assertIn(["docker", "rm", "-f", "test"], [call.args[0] for call in proc.call_args_list])
        self.assertTrue(self.codex_auth.exists())

    @patch("runners.executor.subprocess.run")
    def test_codex_preserves_claim_until_container_is_stopped(self, proc: Mock) -> None:
        os.environ["OCTOBENCH_CHATGPT_CLIENT"] = "codex"
        proc.side_effect = lambda cmd, **kwargs: (
            Mock(returncode=int(cmd[1] == "rm")) if cmd[0] == "docker" else run(cmd, **kwargs)
        )
        executor = self.executor("codex")
        executor._ensure()
        with self.assertRaisesRegex(RuntimeError, "Could not stop"):
            executor.close()
        count = proc.call_count
        with self.assertRaisesRegex(RuntimeError, "in use or needs recovery"):
            self.executor("codex")._ensure()
        self.assertEqual(proc.call_count, count)
        self.assertFalse(self.codex_auth.exists())
        self.assertTrue((self.codex_runtime / "auth.json").exists())

    def test_pi_login_directory_override(self) -> None:
        self.assertEqual(pi_chatgpt_login_dir(), self.pi_login)
        os.environ["OCTOBENCH_PI_LOGIN_DIR"] = ""
        self.assertEqual(pi_chatgpt_login_dir(), self.pi_login)
        override = self.home / "pi-login"
        os.environ["OCTOBENCH_PI_LOGIN_DIR"] = str(override)
        with self.assertRaisesRegex(RuntimeError, "dedicated"):
            pi_chatgpt_login_dir()
        self.pi_login.rename(override)
        self.assertEqual(pi_chatgpt_login_dir(), override)

    def test_pi_rejects_non_oauth_and_mixed_credentials(self) -> None:
        for data in (
            {"openai-codex": {"type": "api_key", "key": "fake"}},
            {"openai-codex": self.oauth, "openai": {"type": "api_key", "key": "fake"}},
        ):
            self.pi_auth.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "dedicated"):
                pi_chatgpt_login_dir()

    def test_pi_accepts_expired_oauth_and_rejects_invalid_expiry(self) -> None:
        # Pi accepts any finite numeric expiry, including already-expired tokens.
        for expires in (-1.7976931348623157e308, -1, 0, 1, 1.7976931348623157e308):
            with self.subTest(expires=expires):
                login = {**self.oauth, "expires": expires}
                self.pi_auth.write_text(json.dumps({"openai-codex": login}), encoding="utf-8")
                self.assertEqual(pi_chatgpt_login_dir(), self.pi_login)
        for expires in (float("-inf"), float("inf"), float("nan"), False, None, ""):
            with self.subTest(expires=expires):
                login = {**self.oauth, "expires": expires}
                self.pi_auth.write_text(json.dumps({"openai-codex": login}), encoding="utf-8")
                with self.assertRaisesRegex(RuntimeError, "dedicated"):
                    pi_chatgpt_login_dir()

    def test_pi_rejects_shared_permissions_resources_and_symlinks(self) -> None:
        for path, mode in ((self.pi_auth, 0o600), (self.pi_login, 0o700)):
            path.chmod(mode | 1)
            with self.assertRaisesRegex(RuntimeError, "dedicated"):
                pi_chatgpt_login_dir()
            path.chmod(mode)
            self.assertEqual(pi_chatgpt_login_dir(), self.pi_login)
        resource = self.pi_login / "extensions"
        resource.mkdir()
        with self.assertRaisesRegex(RuntimeError, "dedicated"):
            pi_chatgpt_login_dir()
        resource.rmdir()
        moved_auth = self.home / "auth.json"
        self.pi_auth.rename(moved_auth)
        self.pi_auth.symlink_to(moved_auth)
        with self.assertRaisesRegex(RuntimeError, "dedicated"):
            pi_chatgpt_login_dir()
