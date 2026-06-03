import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


class ConfigError(Exception):
    pass


REQUIRED_ENV_VARS = (
    "DB_HOST",
    "DB_USER",
    "DB_PASSWORD",
    "API_ENDPOINT",
)


@dataclass(frozen=True)
class AppConfig:
    poll_interval_seconds: int
    fetch_limit: int

    @classmethod
    def from_env(cls):
        missing_vars = [
            env_var for env_var in REQUIRED_ENV_VARS if not os.getenv(env_var)
        ]

        if missing_vars:
            raise ConfigError(
                "Missing required environment variables: "
                + ", ".join(missing_vars)
            )

        return cls(
            poll_interval_seconds=_get_positive_int(
                "POLL_INTERVAL_SECONDS",
                default=20,
            ),
            fetch_limit=_get_positive_int(
                "FETCH_LIMIT",
                default=5,
            ),
        )


def _get_positive_int(env_var, default):
    raw_value = os.getenv(env_var)

    if raw_value is None:
        return default

    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ConfigError(f"{env_var} must be a positive integer.") from exc

    if value < 1:
        raise ConfigError(f"{env_var} must be a positive integer.")

    return value
