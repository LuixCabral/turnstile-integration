import unittest

from api.api import health_check


class ApiTests(unittest.TestCase):
    def test_health_returns_worker_state(self):
        response = health_check()

        self.assertEqual("ok", response["status"])
        self.assertEqual("turnstile-integration-api", response["service"])
        self.assertIn("worker_running", response)
        self.assertIn("last_cycle_at", response)
        self.assertIn("last_error", response)


if __name__ == "__main__":
    unittest.main()
