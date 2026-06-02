import unittest

from fastapi.testclient import TestClient

from api.api import app


class ApiTests(unittest.TestCase):
    def test_health_returns_api_status(self):
        client = TestClient(app)

        response = client.get("/health")

        self.assertEqual(200, response.status_code)
        body = response.json()
        self.assertEqual("ok", body["status"])
        self.assertEqual("turnstile-integration-api", body["service"])
        self.assertIn("started_at", body)
        self.assertIn("last_received_at", body)
        self.assertIn("last_batch_size", body)
        self.assertIn("total_received", body)

    def test_receive_logs_accepts_extractor_payload(self):
        client = TestClient(app)

        response = client.post(
            "/logs",
            json={
                "logs": [
                    {
                        "RA": "1001",
                        "Documento": "12345678900",
                        "Codigo": 501,
                        "Cartao": "ABC",
                        "DataHora": "2026-05-29T12:30:00",
                    }
                ]
            },
        )

        self.assertEqual(201, response.status_code)
        self.assertEqual({"received": 1}, response.json())

        health_response = client.get("/health")
        health_body = health_response.json()
        self.assertIsNotNone(health_body["last_received_at"])
        self.assertEqual(1, health_body["last_batch_size"])
        self.assertGreaterEqual(health_body["total_received"], 1)

    def test_receive_logs_does_not_require_token(self):
        client = TestClient(app)

        response = client.post(
            "/logs",
            json={"logs": []},
        )

        self.assertEqual(201, response.status_code)
        self.assertEqual({"received": 0}, response.json())


if __name__ == "__main__":
    unittest.main()
