import time

from Components.Connection import Connection
from Components.Extractor import Extractor
from Components.Load import Loader

POLL_INTERVAL_SECONDS = 20
FETCH_LIMIT = 5


def run_cycle(extractor, loader):
    print("Starting extraction process...")
    logs, checkpoint = extractor.fetch_logs(limit=FETCH_LIMIT)

    if not logs:
        print("No new logs found.")
        return

    if loader.send_to_api(logs):
        extractor.commit_watermark(checkpoint)
        return

    print("API send failed. Watermark was not committed; batch will retry.")


def main():
    db_conn = Connection()
    connection = db_conn.connect()

    if not connection:
        print("Failed to establish database connection. Exiting.")
        return

    try:
        extractor = Extractor(connection)
        loader = Loader()

        while True:
            run_cycle(extractor, loader)
            time.sleep(POLL_INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("\nExtraction stopped by user.")
    finally:
        connection.close()
        print("Database connection closed.")


if __name__ == "__main__":
    main()


