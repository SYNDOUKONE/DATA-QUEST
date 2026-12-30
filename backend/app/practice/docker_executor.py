import asyncio
import os
import tempfile
import time
import uuid
from pathlib import Path

from app.config import settings
from app.practice.executor import CodeExecutionUnavailable, CodeExecutor, ExecutionResult

SQL_RUNNER = """import json
import sqlite3
import sys

try:
    connection = sqlite3.connect(':memory:')
    cursor = connection.execute(open('/work/main.sql', encoding='utf-8').read())
    rows = cursor.fetchall() if cursor.description else []
    columns = [description[0] for description in cursor.description] if cursor.description else []
    print(json.dumps({'columns': columns, 'rows': rows}, ensure_ascii=False, default=str))
except Exception as error:
    print(str(error), file=sys.stderr)
    sys.exit(1)
"""


class DockerCodeExecutor(CodeExecutor):
    def __init__(self) -> None:
        self.image = "python:3.12-slim"
        self.memory = "128m"
        self.cpus = "0.5"
        self.pids_limit = 64
        self.max_output_chars = settings.code_execution_max_chars
        self.timeout = settings.code_execution_timeout_seconds

    def command(self, name: str, directory: str, language: str) -> list[str]:
        entrypoint = "/work/runner.py" if language == "sql" else "/work/main.py"
        return [
            "docker",
            "run",
            "--rm",
            "--name",
            name,
            "--network",
            "none",
            "--read-only",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "--memory",
            self.memory,
            "--cpus",
            self.cpus,
            "--pids-limit",
            str(self.pids_limit),
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=16m",
            "--user",
            "65532:65532",
            "-v",
            f"{directory}:/work:ro",
            self.image,
            "python",
            "-I",
            entrypoint,
        ]

    async def execute(self, language: str, code: str) -> ExecutionResult:
        if language not in {"python", "sql"}:
            raise ValueError("Unsupported language")
        if len(code) > 10000:
            raise ValueError("Code is too large")

        name = f"dataquest-exec-{uuid.uuid4().hex}"
        started = time.monotonic()
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o755)
            if language == "sql":
                Path(directory, "main.sql").write_text(code, encoding="utf-8")
                Path(directory, "runner.py").write_text(SQL_RUNNER, encoding="utf-8")
            else:
                Path(directory, "main.py").write_text(code, encoding="utf-8")
            for file in Path(directory).iterdir():
                file.chmod(0o444)

            process = None
            try:
                process = await asyncio.create_subprocess_exec(
                    *self.command(name, directory, language),
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=self.timeout + 2)
                exit_code = process.returncode or 0
                output = stdout.decode("utf-8", errors="replace")[-self.max_output_chars :]
                error = stderr.decode("utf-8", errors="replace")[-self.max_output_chars :]
                if "Cannot connect to the Docker daemon" in error or "permission denied" in error.lower():
                    raise CodeExecutionUnavailable("Docker code execution is unavailable")
                return ExecutionResult(
                    exit_code=exit_code,
                    stdout=output,
                    stderr=error,
                    duration_ms=int((time.monotonic() - started) * 1000),
                )
            except asyncio.TimeoutError:
                if process is not None:
                    process.kill()
                    await process.communicate()
                return ExecutionResult(
                    exit_code=124,
                    stdout="",
                    stderr="Execution timed out",
                    duration_ms=int((time.monotonic() - started) * 1000),
                )
            except (FileNotFoundError, OSError) as error:
                raise CodeExecutionUnavailable("Docker code execution is unavailable") from error
            finally:
                try:
                    cleanup = await asyncio.create_subprocess_exec(
                        "docker",
                        "rm",
                        "-f",
                        name,
                        stdout=asyncio.subprocess.DEVNULL,
                        stderr=asyncio.subprocess.DEVNULL,
                    )
                    try:
                        await asyncio.wait_for(cleanup.communicate(), timeout=2)
                    except asyncio.TimeoutError:
                        cleanup.kill()
                        await cleanup.communicate()
                except (FileNotFoundError, OSError):
                    pass
