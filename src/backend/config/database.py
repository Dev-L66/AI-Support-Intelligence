import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pathlib import Path

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[3]

ALEMBIC_ENV = os.getenv("ALEMBIC_ENV", "development")

if ALEMBIC_ENV == "test":
    load_dotenv(BASE_DIR / ".env.test", override=True)
else:
    load_dotenv(BASE_DIR / ".env", override=True)

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

Base = declarative_base()



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally: 
        db.close()