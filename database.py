from sqlalchemy import create_engine
import os

DB_USER = "postgres"
DB_PASSWORD = "admin3600"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "db_monitoringngibar"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)