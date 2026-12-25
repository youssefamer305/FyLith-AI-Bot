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

    def test_search_files_returns_matching_lines(self):
        workspace.write_file(1001, "demo", "src/main.py", b"def greet():\n    return 'hello'\n")
        results = workspace.search_files(1001, "demo", "HELLO")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["path"], "src/main.py")
        self.assertEqual(results[0]["line"], 2)

    def test_move_file_does_not_overwrite(self):
        workspace.write_file(1001, "demo", "old/name.txt", b"keep")
        result = workspace.move_file(1001, "demo", "old/name.txt", "src/name.txt")
        self.assertEqual(result["target"], "src/name.txt")
        self.assertEqual(workspace.read_file(1001, "demo", "src/name.txt"), b"keep")
        with self.assertRaises(workspace.WorkspaceError):
            workspace.move_file(1001, "demo", "src/name.txt", "src/name.txt")

    def test_ai_search_and_move_tools(self):
        workspace.write_file(1001, "demo", "README.md", b"# FyLith")
        search = workspace.ai_workspace_tool(1001, "demo", "workspace_search_files", {"query": "fylith"})
        self.assertEqual(search["matches"][0]["path"], "README.md")
        moved = workspace.ai_workspace_tool(1001, "demo", "workspace_move_file", {
            "source_path": "README.md", "target_path": "docs/README.md"
        })
        self.assertEqual(moved["target"], "docs/README.md")


if __name__ == "__main__":
    unittest.main()
