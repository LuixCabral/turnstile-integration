import unittest
from unittest.mock import Mock, patch

import requests

from Components.Load import Loader


class LoaderTests(unittest.TestCase):
    @patch("Components.Load.requests.post")
    def test_send_to_api_passes_timeout(self, mock_post):
        mock_post.return_value = Mock(status_code=200)
        loader = Loader(
            api_url="https://example.test/logs",
            api_token="token",
            timeout_seconds=7,
        )

        result = loader.send_to_api([{"Codigo": 1}])

        self.assertTrue(result)
        mock_post.assert_called_once_with(
            "https://example.test/logs",
            json={"logs": [{"Codigo": 1}]},
            headers={
                "Authorization": "Bearer token",
                "Content-Type": "application/json",
            },
            timeout=7,
        )

    @patch("Components.Load.requests.post")
    def test_send_to_api_returns_false_on_timeout(self, mock_post):
        mock_post.side_effect = requests.Timeout()
        loader = Loader(
            api_url="https://example.test/logs",
            api_token="token",
            timeout_seconds=7,
        )

        result = loader.send_to_api([{"Codigo": 1}])

        self.assertFalse(result)

    @patch.dict(
        "Components.Load.os.environ",
        {"API_ENDPOINT": "https://endpoint.test/logs", "API_TOKEN": "token"},
        clear=True,
    )
    def test_loader_reads_api_endpoint_env(self):
        loader = Loader()

        self.assertEqual("https://endpoint.test/logs", loader.api_url)
        self.assertEqual("token", loader.api_token)


if __name__ == "__main__":
    unittest.main()
