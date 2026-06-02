from dotenv import load_dotenv

import requests
import os

load_dotenv()

class Loader:
    def __init__(self, api_url=None, timeout_seconds=10):
        self.api_url = api_url or os.getenv("API_ENDPOINT") or os.getenv("API_URL")
        self.timeout_seconds = timeout_seconds

    def send_to_api(self, logs):
        if not logs:
            print("No logs to send.")
            return False

        headers = {
            "Content-Type": "application/json",
        }

        try:
            response = requests.post(
                self.api_url,
                json={"logs": logs},
                headers=headers,
                timeout=self.timeout_seconds,
            )

            if response.status_code in (200, 201):
                print(f"Successfully sent {len(logs)} logs to the API.")
                return True

            print(
                f"Failed to send logs. Status code: {response.status_code}, "
                f"Response: {response.text}"
            )
            return False
        except requests.Timeout:
            print(f"API request timed out after {self.timeout_seconds} seconds.")
            return False
        except Exception as e:
            print(f"Error sending logs to API: {e}")
            return False
