import json
import time

import httpx

from app.config import settings
from app.practice.executor import CodeExecutionUnavailable, CodeExecutor, ExecutionResult


def build_sql_script(sql_code: str) -> str:
    return (
        "import json, sqlite3, sys\n"
        f"SQL = {json.dumps(sql_code)}\n"
        "try:\n"
        "    connection = sqlite3.connect(':memory:')\n"
        "    cursor = connection.execute(SQL)\n"
        "    rows = cursor.fetchall() if cursor.description else []\n"
        "    columns = [d[0] for d in cursor.description] if cursor.description else []\n"
        "    print(json.dumps({'columns': columns, 'rows': rows}, ensure_ascii=False, default=str))\n"
        "except Exception as error:\n"
        "    print(str(error), file=sys.stderr)\n"
        "    sys.exit(1)\n"
    )


class PistonCodeExecutor(CodeExecutor):
    def __init__(self, base_url: str | None = None, api_key: str | None = None) -> None:
        self.base_url = (base_url or settings.code_execution_api_url).rstrip("/")
        self.api_key = api_key if api_key is not None else settings.code_execution_api_key
        self.timeout = settings.code_execution_timeout_seconds
        self.max_output_chars = settings.code_execution_max_chars

    async def execute(self, language: str, code: str) -> ExecutionResult:
        if language not in {"python", "sql"}:
            raise ValueError("Unsupported language")
        if len(code) > 10000:
            raise ValueError("Code is too large")

        script = build_sql_script(code) if language == "sql" else code
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "language": "python",
            "version": "*",
            "files": [{"name": "main.py", "content": script}],
            "run_timeout": self.timeout * 1000,
        }

        started = time.monotonic()
        try:
            async with httpx.AsyncClient(timeout=self.timeout + 5) as client:
                response = await client.post(f"{self.base_url}/execute", json=payload, headers=headers)
        except httpx.HTTPError as error:
            raise CodeExecutionUnavailable("Remote code execution service is unavailable") from error

        if response.status_code >= 400:
            raise CodeExecutionUnavailable(f"Remote code execution failed ({response.status_code})")

        data = response.json()
        run = data.get("run")
        if not isinstance(run, dict):
            raise CodeExecutionUnavailable("Invalid response from code execution service")

        stdout = str(run.get("stdout") or "")[-self.max_output_chars :]
        stderr = str(run.get("stderr") or "")[-self.max_output_chars :]
        exit_code = int(run.get("code") or 0)
        return ExecutionResult(
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            duration_ms=int((time.monotonic() - started) * 1000),
        )
