import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()  # loads the values from .env so os.getenv() can read them

# Build the connection URL from parts. This handles special characters
# in the password (like @ or #) safely.
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

# The engine is the connection to the database
engine = create_engine(DATABASE_URL)

# A session is one "conversation" with the database
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


# All table classes inherit from Base
class Base(DeclarativeBase):
    pass


# FastAPI calls this for every request: open a session, give it to the
# endpoint, then always close it (even if there was an error)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()