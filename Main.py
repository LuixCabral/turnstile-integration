import time

from Components.Worker import ETLWorker
from config import AppConfig, ConfigError


def main():
    try:
        config = AppConfig.from_env()
    except ConfigError as e:
        print(f"Configuration error: {e}")
        return

    worker = ETLWorker(config)

    try:
        worker.initialize()
        worker.state.worker_running = True

        while True:
            worker.run_cycle()
            time.sleep(config.poll_interval_seconds)
    except RuntimeError as e:
        print(e)
    except KeyboardInterrupt:
        print("\nExtraction stopped by user.")
    finally:
        worker.state.worker_running = False

        if worker.connection:
            worker.connection.close()
            print("Database connection closed.")


if __name__ == "__main__":
    main()
