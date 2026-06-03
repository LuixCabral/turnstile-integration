import unittest
from unittest.mock import Mock

from Main import run_cycle


class MainTests(unittest.TestCase):
    def test_run_cycle_does_not_send_or_commit_when_no_logs(self):
        extractor = Mock()
        loader = Mock()
        extractor.fetch_logs.return_value = ([], None)

        run_cycle(extractor, loader, fetch_limit=5)

        extractor.fetch_logs.assert_called_once_with(limit=5)
        loader.send_to_api.assert_not_called()
        extractor.commit_watermark.assert_not_called()

    def test_run_cycle_commits_after_successful_send(self):
        logs = [{"Codigo": 1}]
        checkpoint = {"Codigo": 1, "DataHora": "2026-05-18T09:00:00"}
        extractor = Mock()
        loader = Mock()
        extractor.fetch_logs.return_value = (logs, checkpoint)
        loader.send_to_api.return_value = True

        run_cycle(extractor, loader, fetch_limit=5)

        loader.send_to_api.assert_called_once_with(logs)
        extractor.commit_watermark.assert_called_once_with(checkpoint)

    def test_run_cycle_does_not_commit_after_failed_send(self):
        logs = [{"Codigo": 1}]
        checkpoint = {"Codigo": 1, "DataHora": "2026-05-18T09:00:00"}
        extractor = Mock()
        loader = Mock()
        extractor.fetch_logs.return_value = (logs, checkpoint)
        loader.send_to_api.return_value = False

        run_cycle(extractor, loader, fetch_limit=5)

        loader.send_to_api.assert_called_once_with(logs)
        extractor.commit_watermark.assert_not_called()


if __name__ == "__main__":
    unittest.main()
