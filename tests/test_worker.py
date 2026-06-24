import unittest
from unittest.mock import Mock

from Components.Worker import ETLWorker, WorkerState
from config import AppConfig


class WorkerTests(unittest.TestCase):
    def test_run_cycle_records_error_when_not_initialized(self):
        config = AppConfig(poll_interval_seconds=20, fetch_limit=5)
        state = WorkerState()
        worker = ETLWorker(config, state=state)

        worker.run_cycle()

        self.assertEqual("Worker is not initialized.", worker.state.last_error)

    def test_run_cycle_does_not_commit_when_no_logs(self):
        extractor = Mock()
        extractor.fetch_logs.return_value = ([], None)
        worker = self._worker_with_extractor(extractor)

        worker.run_cycle()

        extractor.fetch_logs.assert_called_once_with(limit=5)
        extractor.commit_watermark.assert_not_called()
        self.assertEqual(0, worker.state.last_batch_size)
        self.assertEqual(0, worker.state.total_received)

    def test_run_cycle_commits_after_local_processing(self):
        logs = [{"Codigo": 1}]
        checkpoint = {"Codigo": 1, "DataHora": "2026-05-18T09:00:00"}
        extractor = Mock()
        extractor.fetch_logs.return_value = (logs, checkpoint)
        worker = self._worker_with_extractor(extractor)

        worker.run_cycle()

        extractor.commit_watermark.assert_called_once_with(checkpoint)
        self.assertEqual(1, worker.state.last_batch_size)
        self.assertEqual(1, worker.state.total_received)
        self.assertIsNotNone(worker.state.last_received_at)
        self.assertIsNone(worker.state.last_error)

    def test_run_cycle_records_error_without_committing(self):
        extractor = Mock()
        extractor.fetch_logs.side_effect = RuntimeError("database failed")
        worker = self._worker_with_extractor(extractor)

        worker.run_cycle()

        extractor.commit_watermark.assert_not_called()
        self.assertEqual("database failed", worker.state.last_error)

    def _worker_with_extractor(self, extractor):
        config = AppConfig(poll_interval_seconds=20, fetch_limit=5)
        state = WorkerState()
        worker = ETLWorker(config, state=state)
        worker.extractor = extractor
        return worker


if __name__ == "__main__":
    unittest.main()
