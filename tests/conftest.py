from pathlib import Path
from dotenv import load_dotenv
from backend.models.tickets_model import Ticket



BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR/".env.test", override=True)

import pytest
from fastapi.testclient import TestClient


from backend.main import app
from backend.config.database import Base, engine, get_db, SessionLocal




@pytest.fixture(scope="session", autouse=True)
def prepare_test_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture()
def db_session():
    db = SessionLocal()
    db.query(Ticket).delete()
    db.commit()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session


    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
