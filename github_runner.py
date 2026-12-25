"""Trigger isolated project builds on ephemeral GitHub-hosted runners."""
from __future__ import annotations

import asyncio
import uuid
from urllib.parse import quote

import aiohttp

SUPPORTED_BUILD_TYPES = {"python", "gradle"}
MAX_ARCHIVE_BYTES = 25 * 1024 * 1024
API_ROOT = "https://api.github.com"


class GitHubRunnerError(RuntimeError):
    pass


async def _request(session, method: str, url: str, *, expected: tuple[int, ...], **kwargs):
    async with session.request(method, url, **kwargs) as response:
        body = await response.text()
        if response.status not in expected:
            raise GitHubRunnerError(
                f"GitHub API returned HTTP {response.status}: {body[:700]}"
            )
        if not body:
            return None
        try:
            return await response.json()
        except (ValueError, aiohttp.ContentTypeError):
            return body


async def start_github_build(
    archive: bytes,
    kind: str,
    token: str,
    repository: str = "youssefamer305/FyLith-AI-Bot",
    workflow: str = "workspace-build.yml",
) -> dict:
    """Upload a short-lived private release asset and dispatch its isolated build."""
    if kind not in SUPPORTED_BUILD_TYPES:
        raise GitHubRunnerError("Supported build types are python and gradle.")
    if not token or not token.strip():
        raise GitHubRunnerError("GitHub build integration is not configured.")
    if not isinstance(archive, bytes) or not archive or len(archive) > MAX_ARCHIVE_BYTES:
        raise GitHubRunnerError("Project ZIP must be between 1 byte and 25 MB.")
    if not repository or "/" not in repository or len(repository.split("/")) != 2:
        raise GitHubRunnerError("RUNNER_GITHUB_REPOSITORY must use owner/repository format.")

    job_id = uuid.uuid4().hex
    tag = f"fylith-job-{job_id}"
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token.strip()}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "FyLith-AI-Workspace",
    }
    timeout = aiohttp.ClientTimeout(total=45)
    async with aiohttp.ClientSession(headers=headers, timeout=timeout) as session:
        release = await _request(
            session,
            "POST",
            f"{API_ROOT}/repos/{repository}/releases",
            expected=(201,),
            json={
                "tag_name": tag,
                "target_commitish": "main",
                "name": f"Temporary FyLith build {job_id}",
                "body": "Temporary private project archive. Automatically removed after the build.",
                "draft": False,
                "prerelease": True,
            },
        )
        release_id = release["id"]
        try:
            upload_url = release["upload_url"].split("{", 1)[0]
            await _request(
                session,
                "POST",
                upload_url + "?name=project.zip",
                expected=(201,),
                data=archive,
                headers={"Content-Type": "application/zip"},
            )
            await _request(
                session,
                "POST",
                f"{API_ROOT}/repos/{repository}/actions/workflows/{quote(workflow, safe='')}/dispatches",
                expected=(204,),
                json={
                    "ref": "main",
                    "inputs": {
                        "job_id": job_id,
                        "release_tag": tag,
                        "kind": kind,
                    },
                },
            )
        except Exception:
            try:
                await _request(
                    session,
                    "DELETE",
                    f"{API_ROOT}/repos/{repository}/releases/{release_id}",
                    expected=(204,),
                )
            except Exception:
                pass
            try:
                await _request(
                    session,
                    "DELETE",
                    f"{API_ROOT}/repos/{repository}/git/refs/tags/{quote(tag, safe='')}",
                    expected=(204, 404),
                )
            except Exception:
                pass
            raise

        workflow_url = f"https://github.com/{repository}/actions/workflows/{workflow}"
        run_url = workflow_url
        runs_url = f"{API_ROOT}/repos/{repository}/actions/workflows/{quote(workflow, safe='')}/runs?per_page=10"
        for _ in range(6):
            await asyncio.sleep(2)
            try:
                result = await _request(session, "GET", runs_url, expected=(200,))
                for run in result.get("workflow_runs", []):
                    if job_id in (run.get("display_title") or ""):
                        run_url = run.get("html_url") or workflow_url
                        return {
                            "job_id": job_id,
                            "kind": kind,
                            "run_url": run_url,
                            "status": run.get("status", "queued"),
                        }
            except GitHubRunnerError:
                break

    return {
        "job_id": job_id,
        "kind": kind,
        "run_url": run_url,
        "status": "dispatched",
    }
