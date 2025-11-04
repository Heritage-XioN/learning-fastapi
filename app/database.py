import time
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = 'postgresql://postgres:heritage2001@localhost/fastapi'
engine = create_engine(DATABASE_URL)
Sessionlocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# creating DB connection logic with the psycopg2 driver for PostgreSQL
while True:
    try:
        conn = psycopg2.connect(host="localhost", database="fastapi", user="postgres",
                                password="heritage2001", cursor_factory=RealDictCursor)
        cursor = conn.cursor()
        print('DB connection was sucessfull')
        break
    except Exception as error:
        print('DB connection failed')
        print('error', error)
        time.sleep(2)


def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close()
