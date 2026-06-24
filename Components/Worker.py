import asyncio
from datetime import datetime, timezone

from Components.Connection import Connection
from Components.Extractor import Extractor


class WorkerState:
    def __init__(self):
        self.started_at = datetime.now(timezone.utc)
        self.worker_running = False
        self.last_cycle_at = None
        self.last_received_at = None
        self.last_batch_size = 0
        self.total_received = 0
        self.last_error = None

    def record_success(self, batch_size):
        now = datetime.now(timezone.utc)
        self.last_cycle_at = now
        self.last_error = None
        self.last_batch_size = batch_size

        if batch_size > 0:
            self.last_received_at = now
            self.total_received += batch_size

    def record_error(self, error):
        self.last_cycle_at = datetime.now(timezone.utc)
        self.last_error = str(error)

    def as_dict(self):
        return {
            "started_at": self.started_at,
            "worker_running": self.worker_running,
            "last_cycle_at": self.last_cycle_at,
            "last_received_at": self.last_received_at,
            "last_batch_size": self.last_batch_size,
            "total_received": self.total_received,
            "last_error": self.last_error,
        }


class ETLWorker:
    def __init__(
        self,
        config,
        state=None,
        connection_factory=None,
        extractor_factory=None,
    ):
        self.config = config
        self.state = state or WorkerState()
        self.connection_factory = connection_factory or Connection
        self.extractor_factory = extractor_factory or Extractor
        self.connection = None
        self.extractor: Extractor | None = None
        self.task = None

    def initialize(self):
        db_connection = self.connection_factory()
        self.connection = db_connection.connect()

        if not self.connection:
            raise RuntimeError("Failed to establish database connection.")

        self.extractor = self.extractor_factory(self.connection)

    async def start(self):
        if self.task and not self.task.done():
            return

        self.initialize()
        self.state.worker_running = True
        self.task = asyncio.create_task(self.run_forever())

    async def stop(self):
        self.state.worker_running = False

        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

        if self.connection:
            self.connection.close()

    async def run_forever(self):
        try:
            while self.state.worker_running:
                await asyncio.to_thread(self.run_cycle)
                await asyncio.sleep(self.config.poll_interval_seconds)
        except asyncio.CancelledError:
            raise
        except Exception as error:
            self.state.record_error(error)
            self.state.worker_running = False

    def run_cycle(self):
        try:
            print("Starting extraction process...")
            if self.extractor is None:
                raise RuntimeError("Worker is not initialized.")

            logs, checkpoint = self.extractor.fetch_logs(
                limit=self.config.fetch_limit
            )

            if not logs:
                print("No new logs found.")
                self.state.record_success(0)
                return

            batch_size = len(logs)
            #TO-DO : Send logs to the external API.
            print(f"Processed {batch_size} logs.")
            self.extractor.commit_watermark(checkpoint)
            self.state.record_success(batch_size)
        except Exception as error:
            self.state.record_error(error)
            print(f"ETL cycle failed: {error}")
