"""Декоратор логирования действий."""
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

AUDIT_LOG_PATH = Path("audit.log")


def log_action(log_file: Path = AUDIT_LOG_PATH) -> Callable[[F], F]:
    """Декоратор: пишет в audit.log время, имя функции, аргументы и результат."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            args_repr = ", ".join(repr(arg) for arg in args)
            kwargs_repr = ", ".join(f"{key}={val!r}" for key, val in kwargs.items())
            all_args = ", ".join(part for part in (args_repr, kwargs_repr) if part)

            try:
                result = func(*args, **kwargs)
                entry = (
                    f"[{timestamp}] {func.__name__}({all_args}) "
                    f"-> SUCCESS: {result!r}\n"
                )
                with log_file.open("a", encoding="utf-8") as file:
                    file.write(entry)
                return result
            except Exception as exc:
                entry = (
                    f"[{timestamp}] {func.__name__}({all_args}) "
                    f"-> ERROR ({type(exc).__name__}): {exc}\n"
                )
                with log_file.open("a", encoding="utf-8") as file:
                    file.write(entry)
                raise

        return wrapper  # type: ignore[return-value]

    return decorator
