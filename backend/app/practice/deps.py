from app.config import settings
from app.practice.docker_executor import DockerCodeExecutor
from app.practice.executor import CodeExecutor, UnavailableCodeExecutor


def get_code_executor() -> CodeExecutor:
    if settings.code_execution_enabled:
        return DockerCodeExecutor()
    return UnavailableCodeExecutor()
