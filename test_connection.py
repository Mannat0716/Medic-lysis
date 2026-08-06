from sqlalchemy import create_engine

USERNAME = "avnadmin"

HOST = "mysql-63a9db1-mannatkoul24-3b5f.c.aivencloud.com"
PORT = 21312
DATABASE = "defaultdb"

from utils.database import get_engine

engine = get_engine()

with engine.connect() as conn:
    print("Connection successful!")