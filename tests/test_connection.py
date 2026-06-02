import unittest
from unittest.mock import patch

from Components.Connection import Connection


class ConnectionTests(unittest.TestCase):
    @patch.dict(
        "Components.Connection.os.environ",
        {
            "DB_HOST": "10.3.10.46",
            "DB_PORT": "1433",
            "DB_USER": "user",
            "DB_PASSWORD": "pa:ss",
            "DB_NAME": "TopAcesso",
        },
        clear=True,
    )
    def test_get_engine_builds_url_with_database(self):
        connection = Connection()
        url = connection.build_url()

        self.assertEqual("10.3.10.46", url.host)
        self.assertEqual(1433, url.port)
        self.assertEqual("TopAcesso", url.database)

    @patch.dict(
        "Components.Connection.os.environ",
        {
            "DB_HOST": "10.3.10.46",
            "DB_PORT": "1433",
            "DB_USER": "user",
            "DB_PASSWORD": "password",
            "DB_NAME": r"10.3.10.46\SQLEXPRESS",
        },
        clear=True,
    )
    def test_db_name_with_instance_is_ignored_as_database_name(self):
        connection = Connection()
        url = connection.build_url()

        self.assertEqual("10.3.10.46", url.host)
        self.assertEqual(1433, url.port)
        self.assertIsNone(url.database)


if __name__ == "__main__":
    unittest.main()
