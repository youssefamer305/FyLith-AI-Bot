import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from runner.execute import RunnerError, build_command, extract_project


class RunnerSafetyTests(unittest.TestCase):
    def test_extracts_normal_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "project.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("src/main.py", "print('hello')")
            output = root / "out"
            output.mkdir()
            extract_project(archive, output)
            self.assertEqual((output / "src/main.py").read_text(), "print('hello')")

    def test_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "unsafe.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("../escape.txt", "no")
            output = root / "out"
            output.mkdir()
            with self.assertRaises(RunnerError):
                extract_project(archive, output)
            self.assertFalse((root / "escape.txt").exists())

    def test_only_fixed_build_commands_are_available(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(build_command("python", root), ["python", "-m", "unittest", "discover", "-v"])
            with self.assertRaises(RunnerError):
                build_command("shell", root)

    def test_gradle_wrapper_is_selected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "gradlew").write_text("#!/bin/sh\nexit 0\n")
            self.assertEqual(build_command("gradle", root), ["./gradlew", "--no-daemon", "build"])


if __name__ == "__main__":
    unittest.main()
