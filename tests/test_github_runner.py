import unittest

from github_runner import GitHubRunnerError, start_github_build


class GitHubRunnerValidationTests(unittest.IsolatedAsyncioTestCase):
    async def test_rejects_unsupported_build_type(self):
        with self.assertRaises(GitHubRunnerError):
            await start_github_build(b"zip", "shell", "token")

    async def test_requires_token(self):
        with self.assertRaises(GitHubRunnerError):
            await start_github_build(b"zip", "python", "")

    async def test_rejects_empty_or_oversized_archive(self):
        with self.assertRaises(GitHubRunnerError):
            await start_github_build(b"", "python", "token")
        with self.assertRaises(GitHubRunnerError):
            await start_github_build(b"x" * (25 * 1024 * 1024 + 1), "python", "token")

    async def test_requires_owner_repository_format(self):
        with self.assertRaises(GitHubRunnerError):
            await start_github_build(b"zip", "python", "token", repository="invalid")

    async def test_rejects_unsupported_java_version(self):
        with self.assertRaises(GitHubRunnerError):
            await start_github_build(b"zip", "gradle", "token", java_version="19")


if __name__ == "__main__":
    unittest.main()
