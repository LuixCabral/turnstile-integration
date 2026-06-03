import unittest
from unittest.mock import patch

from config import AppConfig, ConfigError


class ConfigTests(unittest.TestCase):
    def test_reads_poll_interval_and_fetch_limit_from_env(self):
        with patch.dict(
            "config.os.environ",
            {
                "DB_HOST": "10.3.10.46",
                "DB_USER": "user",
                "DB_PASSWORD": "password",
                "API_ENDPOINT": "http://localhost:8000/logs",
                "POLL_INTERVAL_SECONDS": "30",
                "FETCH_LIMIT": "10",
            },
            clear=True,
        ):
            config = AppConfig.from_env()

        self.assertEqual(30, config.poll_interval_seconds)
        self.assertEqual(10, config.fetch_limit)

    def test_uses_defaults_for_optional_poll_settings(self):
        with patch.dict(
            "config.os.environ",
            {
                "DB_HOST": "10.3.10.46",
                "DB_USER": "user",
                "DB_PASSWORD": "password",
                "API_ENDPOINT": "http://localhost:8000/logs",
            },
            clear=True,
        ):
            config = AppConfig.from_env()

        self.assertEqual(20, config.poll_interval_seconds)
        self.assertEqual(5, config.fetch_limit)

    def test_raises_clear_error_when_required_env_is_missing(self):
        with patch.dict("config.os.environ", {}, clear=True):
            with self.assertRaisesRegex(
                ConfigError,
                "Missing required environment variables: "
                "DB_HOST, DB_USER, DB_PASSWORD, API_ENDPOINT",
            ):
                AppConfig.from_env()

    def test_raises_clear_error_when_poll_interval_is_invalid(self):
        with patch.dict(
            "config.os.environ",
            {
                "DB_HOST": "10.3.10.46",
                "DB_USER": "user",
                "DB_PASSWORD": "password",
                "API_ENDPOINT": "http://localhost:8000/logs",
                "POLL_INTERVAL_SECONDS": "0",
            },
            clear=True,
        ):
            with self.assertRaisesRegex(
                ConfigError,
                "POLL_INTERVAL_SECONDS must be a positive integer.",
            ):
                AppConfig.from_env()


if __name__ == "__main__":
    unittest.main()
