# FyLith isolated build worker (MVP)

This worker runs project build/test commands in disposable Docker containers. It is
intentionally separate from the Discord bot process. The bot must not receive Docker
socket access and must never execute user-supplied shell commands directly.

## Build the worker images

From the repository root:

```sh
docker build -f runner/Dockerfile.python -t fylith-runner-python:latest .
docker build -f runner/Dockerfile.gradle -t fylith-runner-gradle:latest .
```

## Run a project archive

Export a project from FyLith as ZIP, then run on a dedicated Linux VM with Docker:

```sh
python runner/execute.py --archive project.zip --kind python
python runner/execute.py --archive project.zip --kind gradle --timeout 900
```

Python jobs run unittest discovery. Gradle jobs run `gradle build` or the project's
`gradlew build` wrapper. No arbitrary command string is accepted.

## Isolation defaults

- One disposable container per job; container is removed after completion.
- No network access by default (`--network none`).
- 2 GB memory, 2 CPUs, 256 processes, 10-minute default timeout (30-minute maximum).
- Read-only container root, non-root UID, no Linux capabilities, no-new-privileges.
- No host home directory, environment secrets, or Docker socket mounted in the job.
- ZIP extraction rejects traversal paths and symlinks; caps archive size, extracted
  size, and file count.

Gradle/Minecraft projects often need to download dependencies. Network access is
therefore an explicit opt-in: set `RUNNER_ALLOW_NETWORK=true` on the worker host.
Only enable it on a dedicated VM containing no credentials or private data. Network
mode is broad outbound access, not an allowlist, and should be replaced with a
restricted dependency proxy before production use.

## Important security boundary

Docker containers share the host kernel and are not a hardened hostile-code sandbox.
Run this worker only on a dedicated, disposable VM with no production secrets, no
sensitive mounted volumes, and no access to the bot's database or storage. Do not
deploy it on the same host/container as FyLith. For stronger isolation, use a
microVM/gVisor/Kata-based executor before allowing arbitrary public workloads.

## Current MVP limitations

- Local CLI worker only; no authenticated API/queue or Discord integration yet.
- Supported job types: Python unittest and Gradle build.
- Gradle dependencies require explicit network opt-in or pre-populated dependency
  caches (cache mounting is not implemented).
- Build output is streamed to the worker console; result reporting back to Discord
  is the next integration step.
