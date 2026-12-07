
import pytest
from unittest.mock import MagicMock
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.main import app
from app.database import get_db


@pytest.fixture
def client():
    # Create a mock database
    mock_db = MagicMock()

    # By default, database searches find no record
    mock_db.query.return_value.filter.return_value.first.return_value = None

    # Make the mock database accessible to our tests
    app.state.mock_db = mock_db

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# TEST 1: API health check
def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "database": "connected"
    }


# TEST 2: Transfer does not exist
def test_get_transfer_not_found(client):
    response = client.get("/transfers/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Transfer not found"


# TEST 3: Reject amount below minimum
def test_create_transfer_rejects_amount_below_minimum(client):
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 5
        }
    )

    assert response.status_code == 400


# TEST 4: Reject amount above maximum
def test_create_transfer_rejects_amount_above_maximum(client):
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 1001
        }
    )

    assert response.status_code == 400


# TEST 5: Successfully create a transfer
def test_create_transfer_successfully(client):
    mock_db = app.state.mock_db

    # Pretend the customer and recipient exist
    customer_query = MagicMock()
    customer_query.filter.return_value.first.return_value = MagicMock()

    recipient_query = MagicMock()
    recipient_query.filter.return_value.first.return_value = MagicMock()

    mock_db.query.side_effect = [
        customer_query,
        recipient_query
    ]

    # Simulate PostgreSQL assigning an ID and creation date
    def refresh_transfer(transfer):
        transfer.id = 123
        transfer.created_at = datetime.now(timezone.utc)

    mock_db.refresh.side_effect = refresh_transfer

    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": "100.00"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 123
    assert data["amount"] == "100.00"
    assert data["fee"] == "3.00"
    assert data["total"] == "103.00"
    assert data["status"] == "PENDING"

    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()


# TEST 6: Successfully cancel a pending transfer
def test_cancel_pending_transfer(client):
    mock_db = app.state.mock_db

    transfer = MagicMock()
    transfer.id = 123
    transfer.customer_id = 1
    transfer.recipient_id = 1
    transfer.amount = 100
    transfer.fee = 3
    transfer.total = 103
    transfer.status = "PENDING"
    transfer.created_at = datetime.now(timezone.utc)

    mock_db.query.return_value.filter.return_value.first.return_value = transfer

    response = client.patch("/transfers/123/cancel")

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"
    assert transfer.status == "CANCELLED"

    mock_db.commit.assert_called_once()


# TEST 7: Do not cancel a paid transfer
def test_cannot_cancel_paid_transfer(client):
    mock_db = app.state.mock_db

    transfer = MagicMock()
    transfer.id = 124
    transfer.customer_id = 1
    transfer.recipient_id = 1
    transfer.amount = 100
    transfer.fee = 3
    transfer.total = 103
    transfer.status = "PAID"
    transfer.created_at = datetime.now(timezone.utc)

    mock_db.query.return_value.filter.return_value.first.return_value = transfer

    response = client.patch("/transfers/124/cancel")

    assert response.status_code == 409
    assert response.json()["detail"] == "Only pending transfers can be cancelled"

    # A paid transfer must remain paid
    assert transfer.status == "PAID"

    # No database commit should happen
    mock_db.commit.assert_not_called()
