from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ExecutionResult:
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: int


class CodeExecutionUnavailable(Exception):
    pass


class CodeExecutor(ABC):
    @abstractmethod
    async def execute(self, language: str, code: str) -> ExecutionResult:
        raise NotImplementedError


class UnavailableCodeExecutor(CodeExecutor):
    async def execute(self, language: str, code: str) -> ExecutionResult:
        raise CodeExecutionUnavailable("Code execution service is not configured")
