from app.config import settings
from app.practice.docker_executor import DockerCodeExecutor
from app.practice.executor import CodeExecutor, UnavailableCodeExecutor
from app.practice.piston_executor import PistonCodeExecutor


def get_code_executor() -> CodeExecutor:
    if not settings.code_execution_enabled:
        return UnavailableCodeExecutor()
    if settings.code_execution_provider.lower() == "piston":
        return PistonCodeExecutor()
    return DockerCodeExecutor()
