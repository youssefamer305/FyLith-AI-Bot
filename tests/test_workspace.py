import tempfile
import unittest
from pathlib import Path

import workspace


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_root = workspace.WORKSPACE_ROOT
        workspace.WORKSPACE_ROOT = Path(self.temp_dir.name)
        workspace.create_project(1001, "demo")

    def tearDown(self):
        workspace.WORKSPACE_ROOT = self.original_root
        self.temp_dir.cleanup()

    def test_user_projects_are_isolated(self):
        workspace.write_file(1001, "demo", "src/main.py", b"print('hello')")
        with self.assertRaises(workspace.WorkspaceError):
            workspace.read_file(2002, "demo", "src/main.py")

    def test_path_traversal_is_rejected(self):
        with self.assertRaises(workspace.WorkspaceError):
            workspace.write_file(1001, "demo", "../outside.txt", b"no")

    def test_ai_tools_are_scoped_to_active_project(self):
        result = workspace.ai_workspace_tool(
            1001, "demo", "workspace_write_file",
            {"path": "README.md", "content": "# Demo"},
        )
        self.assertEqual(result["bytes_written"], 6)
        read = workspace.ai_workspace_tool(
            1001, "demo", "workspace_read_file", {"path": "README.md"}
        )
        self.assertEqual(read["content"], "# Demo")
        self.assertEqual(
            workspace.ai_workspace_tool(1001, "demo", "workspace_list_files", {}),
            {"files": ["README.md"]},
        )

    def test_file_size_limit(self):
        with self.assertRaises(workspace.WorkspaceError):
            workspace.write_file(1001, "demo", "large.bin", b"x" * (workspace.MAX_FILE_BYTES + 1))

    def test_delete_file(self):
        workspace.write_file(1001, "demo", "remove.txt", b"remove")
        self.assertTrue(workspace.delete_file(1001, "demo", "remove.txt"))
        self.assertFalse(workspace.delete_file(1001, "demo", "remove.txt"))


if __name__ == "__main__":
    unittest.main()
