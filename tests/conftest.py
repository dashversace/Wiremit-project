import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.main import app
from app.models import Base, Customer, Recipient, Transfer


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)

    with TestingSession() as session:
        session.add_all(
            [
                Customer(id=1, name="Maya Chen"),
                Customer(id=2, name="Daniel Moyo"),
                Recipient(id=1, customer_id=1, name="Liam Chen"),
                Recipient(id=2, customer_id=2, name="Tariro Moyo"),
                Transfer(
                    id=1,
                    customer_id=1,
                    recipient_id=1,
                    amount=100,
                    fee=3,
                    total=103,
                    status="PENDING",
                ),
                Transfer(
                    id=2,
                    customer_id=1,
                    recipient_id=1,
                    amount=50,
                    fee=2,
                    total=52,
                    status="PAID",
                ),
            ]
        )
        session.commit()

    def override_get_db():
        with TestingSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()
