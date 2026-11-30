import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def register(client, name, email, role="patient"):
    response = client.post("/api/register", json={
        "name": name,
        "email": email,
        "password": "prototype-password-123",
        "role": role,
        "language": "hi-IN",
    })
    assert response.status_code == 201, response.text
    token = client.get("/api/csrf").json()["csrf_token"]
    return response.json(), {"X-CSRF-Token": token}


@pytest.fixture
def register_user():
    return register
