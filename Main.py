import time

from Components.Connection import Connection
from Components.Extractor import Extractor
from Components.Load import Loader
from config import AppConfig, ConfigError


def run_cycle(extractor, loader, fetch_limit):
    print("Starting extraction process...")
    logs, checkpoint = extractor.fetch_logs(limit=fetch_limit)

    if not logs:
        print("No new logs found.")
        return

    if loader.send_to_api(logs):
        extractor.commit_watermark(checkpoint)
        return

    print("API send failed. Watermark was not committed; batch will retry.")


def main():
    try:
        config = AppConfig.from_env()
    except ConfigError as e:
        print(f"Configuration error: {e}")
        return

    db_conn = Connection()
    connection = db_conn.connect()

    if not connection:
        print("Failed to establish database connection. Exiting.")
        return

    try:
        extractor = Extractor(connection)
        loader = Loader()

        while True:
            run_cycle(extractor, loader, config.fetch_limit)
            time.sleep(config.poll_interval_seconds)
    except KeyboardInterrupt:
        print("\nExtraction stopped by user.")
    finally:
        connection.close()
        print("Database connection closed.")


if __name__ == "__main__":
    main()
