import os

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy.engine import URL
from sqlalchemy import create_engine, text

from config_loader import load_config

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load local environment variables
load_dotenv(PROJECT_ROOT / ".env")

def create_db_engine():
    config = load_config()
    db_config = config["database"]
    
    password = os.getenv("DB_PASSWORD", "")
    if not password:
        raise RuntimeError("DB_PASSWORD is missing or empty in .env")
    
    connection_url = URL.create(
        drivername="postgresql+psycopg",
        username=db_config["user"],
        password=password,
        host=db_config["host"],
        port=db_config["port"],
        database=db_config["database"],
    )
    
    engine = create_engine(
        connection_url,
        pool_pre_ping=True
    )
    
    return engine

def test_connection():
    engine = create_db_engine()
    
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database(), current_user")
            ).one()
            
            print("Database connection successful!")
            print(f"Database: {result.current_database}")
            print(f"User: {result.current_user}")

    finally:
        engine.dispose()
        
if __name__ == "__main__":
    test_connection()