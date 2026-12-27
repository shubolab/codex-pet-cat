"""Exercise only disposable Codex homes and never launch the desktop app."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/codex-pet-cat"
sys.path.insert(0, str(SKILL / "scripts"))
import install  # noqa: E402
from verify_package import ASSETS, CATS, FILES, verify, webp_size  # noqa: E402


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix="cat test ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.profile = self.root / "profile"
        self.pets = self.profile / "pets"
        self.yiyi = self.pets / CATS["yiyi"]
        self.xiaomi = self.pets / CATS["xiaomi"]
        self.yaoling = self.pets / CATS["yaoling"]

    def cli(self, *args, script="install.py", success=True, skill=SKILL):
        result = subprocess.run(
            [sys.executable, "-B", f"scripts/{script}", *map(str, args)],
            cwd=skill,
            capture_output=True,
            text=True,
            env=dict(os.environ, CODEX_HOME=str(self.profile)),
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout if success else result.stderr + result.stdout

    def test_check_bundle_without_installing(self):
        result = json.loads(self.cli("--all", script="verify_package.py"))
        self.assertTrue(result["ok"])
        self.assertCountEqual(
            [Path(item["package"]).name for item in result["packages"]],
            ["codex-cat-yiyi", "codex-cat-xiaomi", "codex-cat-yaoling"],
        )
        self.assertFalse(self.profile.exists())

    def test_yaoling_only(self):
        output = self.cli("yaoling")
        self.assertIn(f"installed_pet={self.yaoling}", output)
        self.assertEqual(list(self.pets.iterdir()), [self.yaoling])
        self.assertEqual(
            json.loads((self.yaoling / "pet.json").read_bytes())["displayName"], "幺零"
        )
        self.cli(self.yaoling, script="verify_package.py")

    def test_add_yaoling_to_an_existing_pair(self):
        for name in ("yiyi", "xiaomi"):
            self.cli(name)
        self.assertFalse(self.yaoling.exists())
        pets = (self.yiyi, self.xiaomi)
        before = [p.stat().st_ino for p in pets]
        self.cli("all")
        self.assertEqual(before, [p.stat().st_ino for p in pets])
        for pet in (*pets, self.yaoling):
            verify(pet)

    def test_install_selection_and_fill_missing_without_replacing(self):
        self.cli("yiyi")
        self.assertFalse(self.xiaomi.exists())
        local = self.yiyi / "keep"
        local.write_bytes(b"custom")
        original = [path.stat().st_ino for path in (self.yiyi, self.yiyi / "pet.json")]
        for flags in [(), ("--backup",)]:
            output = self.cli("all", *flags)
            self.assertIn("preflight=ok", output)
            self.assertNotIn("backup_pet=", output)
            self.assertEqual(output.count("installed_pet="), 3)
            self.assertEqual(local.read_bytes(), b"custom")
            self.assertEqual(
                original, [p.stat().st_ino for p in (self.yiyi, self.yiyi / "pet.json")]
            )
            for path in (self.yiyi, self.xiaomi, self.yaoling):
                self.assertIn(f"installed_pet={path}", output)
                for name in FILES:
                    self.assertEqual(
                        (path / name).read_bytes(), (ASSETS / path.name / name).read_bytes()
                    )
                verify(path)

    def test_conflict_aborts_entire_set_then_backup_preserves_user_data(self):
        self.xiaomi.mkdir(parents=True)
        (self.xiaomi / "custom").write_bytes(b"old")
        self.assertIn("--backup", self.cli("all", success=False))
        self.assertFalse(self.yiyi.exists())
        self.assertFalse(self.yaoling.exists())
        output = self.cli("all", "--backup")
        backup = Path(
            next(
                row.split("=", 1)[1] for row in output.splitlines() if row.startswith("backup_pet=")
            )
        )
        self.assertEqual((backup / "custom").read_bytes(), b"old")
        self.assertFalse((self.xiaomi / "custom").exists())
        verify(self.yiyi)
        verify(self.xiaomi)
        verify(self.yaoling)

    def test_installed_verification_uses_bundled_hashes(self):
        self.cli("xiaomi")
        self.assertFalse(self.yiyi.exists())
        self.cli(self.xiaomi, script="verify_package.py")
        (self.xiaomi / "pet.json").write_bytes(b"{}")
        (self.xiaomi / "checksums.sha256").write_bytes(b"local")
        self.assertIn("SHA-256", self.cli(self.xiaomi, script="verify_package.py", success=False))

    def test_broken_source_rejected_before_profile_creation(self):
        skill = self.root / "skill"
        shutil.copytree(SKILL, skill)
        image = skill / "assets" / self.yaoling.name / "spritesheet.webp"
        image.write_bytes(image.read_bytes()[:-1])
        with self.assertRaises(ValueError):
            webp_size(image.read_bytes())
        self.assertIn("SHA-256", self.cli("all", success=False, skill=skill))
        self.assertFalse(self.profile.exists())

    def test_existing_file_preserved_even_with_backup(self):
        self.pets.mkdir(parents=True)
        self.xiaomi.write_bytes(b"keep")
        self.cli("all", "--backup", success=False)
        self.assertEqual(self.xiaomi.read_bytes(), b"keep")
        self.assertFalse(self.yiyi.exists())

    def test_symlink_destination_rejected(self):
        self.pets.mkdir(parents=True)
        try:
            self.xiaomi.symlink_to(self.root, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        self.cli("all", "--backup", success=False)
        self.assertTrue(self.xiaomi.is_symlink())
        self.assertFalse(self.yiyi.exists())

    def test_rollback_all_if_last_target_fails_verification(self):
        self.yiyi.mkdir(parents=True)
        (self.yiyi / "local").write_bytes(b"keep")

        def fail_last(directory):
            if directory == self.yaoling:
                raise ValueError("injected failure")
            verify(directory)

        with patch.object(install, "verify", fail_last):
            with self.assertRaisesRegex(ValueError, "injected failure"):
                install.publish(self.pets, list(CATS.values()), backup=True)
        self.assertFalse(self.xiaomi.exists())
        self.assertFalse(self.yaoling.exists())
        self.assertEqual((self.yiyi / "local").read_bytes(), b"keep")

    def test_trial_failure_prevents_real_install_and_settings(self):
        with (
            patch.dict(os.environ, CODEX_HOME=str(self.profile)),
            patch.object(sys, "argv", ["install.py", "all", "--open-settings"]),
            patch.object(install, "publish", side_effect=ValueError("trial failed")) as trial,
            patch.object(install, "open_settings") as opener,
            redirect_stderr(StringIO()),
        ):
            self.assertEqual(install.main(), 1)
            self.assertNotEqual(trial.call_args.args[0], self.pets)
            trial.assert_called_once()
            opener.assert_not_called()
        self.assertFalse(self.profile.exists())

    def test_settings_requested_after_successful_verification(self):
        def launch():
            verify(self.yiyi)
            verify(self.xiaomi)
            verify(self.yaoling)

        with (
            patch.dict(os.environ, CODEX_HOME=str(self.profile)),
            patch.object(sys, "argv", ["install.py", "all", "--open-settings"]),
            patch.object(install, "open_settings", side_effect=launch) as opener,
            redirect_stdout(StringIO()),
        ):
            self.assertEqual(install.main(), 0)
            opener.assert_called_once()


if __name__ == "__main__":
    unittest.main()
