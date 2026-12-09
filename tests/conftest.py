from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR/".env.test", override=True)



from backend.models.tickets_model import Ticket

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.config.database import engine, get_db, SessionLocal


import os
from alembic import command
from alembic.config import Config

from backend.models.users_model import User
from backend.core.security import hash_password
from backend.utils.jwt_util import create_access_token

@pytest.fixture(scope="session", autouse=True)
def prepare_test_database():
    database_name = engine.url.database
    if database_name != "support_intelligence_test":
        raise RuntimeError(f"Unsafe database connection: {database_name}."  "Tests can only run on support_intelligence_test.")
    
    previous_env = os.getenv("ALEMBIC_ENV")
    os.environ["ALEMBIC_ENV"] = "test"
    try:
        alembic_cfg = Config(str(BASE_DIR/"alembic.ini"))
        command.upgrade(alembic_cfg, "head")
       
    finally:
        if previous_env is None:
            os.environ.pop("ALEMBIC_ENV", None)
        else:
            os.environ["ALEMBIC_ENV"] = previous_env
    yield

@pytest.fixture()
def db_session():
    
    connection = engine.connect()
    transaction = connection.begin()
    test_session = SessionLocal(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )
    try:
        yield test_session
    finally:
        test_session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session


    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

@pytest.fixture()
def authenticated_client(client, db_session):
    user = User(
        email="sdkd@gmail.com",
        hashed_password = hash_password("hello123"),
        is_verified = True
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    access_token = create_access_token(user.id)

    client.headers.update({"Authorization":f"Bearer {access_token}"})

    return client
