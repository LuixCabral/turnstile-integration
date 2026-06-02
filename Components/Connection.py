import os
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from dotenv import load_dotenv

load_dotenv()


class Connection:
    def __init__(self):
        self.host = os.getenv('DB_HOST')
        self.port = os.getenv('DB_PORT')
        self.user = os.getenv('DB_USER')
        self.password = os.getenv('DB_PASSWORD')
        self.database = os.getenv('DB_DATABASE')

        if self.database is None:
            db_name = os.getenv('DB_NAME')
            self.database = None if db_name and "\\" in db_name else db_name

    def get_engine(self):
        try:
            return create_engine(self.build_url())
        except Exception as e:
            print(f"Error creating database engine: {e}")
            return None

    def build_url(self):
        return URL.create(
            "mssql+pymssql",
            username=self.user,
            password=self.password,
            host=self.host,
            port=int(self.port) if self.port else None,
            database=self.database,
        )

    def connect(self):
        try:
            engine = self.get_engine()
            connection = engine.connect()
            print(f"Successfully connected to {self.database} database.")
            return connection
        except Exception as e:
            print(f"Error connecting to the database: {e}")
            return None
