import os
import pandas as pd
import sqlalchemy
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()

def connect_to_postgres():
    try:
        db_name = os.getenv('DB_NAME')
        db_user = os.getenv('DB_USER')
        db_pass = os.getenv('DB_PASS')
        db_host = os.getenv('DB_HOST')
        db_port = os.getenv('DB_PORT', '5432')

        database_url = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
        engine = sqlalchemy.create_engine(database_url)
        return engine
    except Exception as e:
        print(f"Failed to connect to database: {e}")
        return None

def execute_query(query):
    """
    Execute an SQL query and return the result as a DataFrame.
    """
    try:
        engine = connect_to_postgres()
        if engine:
            with engine.connect() as conn:
                result = conn.execute(text(query))
                return pd.DataFrame(result.fetchall(), columns=result.keys())
        return None
    except Exception as e:
        print(f"Query execution error: {e}")
        return None
