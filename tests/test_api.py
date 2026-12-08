from decimal import Decimal


def test_create_and_fetch_transfer(client):
    response = client.post(
        "/transfers",
        json={"customerId": 1, "recipientId": 1, "amount": "66.67"},
    )

    assert response.status_code == 201
    created = response.json()
    assert created["status"] == "PENDING"
    assert created["customerId"] == 1
    assert "createdAt" in created
    assert Decimal(created["fee"]) == Decimal("2.00")
    assert Decimal(created["total"]) == Decimal("68.67")

    fetched = client.get(f"/transfers/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == created["id"]


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_transfer_rejects_invalid_amount(client):
    response = client.post(
        "/transfers",
        json={"customerId": 1, "recipientId": 1, "amount": "9.99"},
    )

    assert response.status_code == 400
    assert "between 10.00 and 1000.00" in response.json()["detail"]


def test_create_transfer_rejects_recipient_from_another_customer(client):
    response = client.post(
        "/transfers",
        json={"customerId": 1, "recipientId": 2, "amount": "10.00"},
    )

    assert response.status_code == 400
    assert "does not belong" in response.json()["detail"]


def test_cancel_pending_transfer_and_conflict_for_paid_transfer(client):
    cancelled = client.patch("/transfers/1/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "CANCELLED"

    conflict = client.patch("/transfers/2/cancel")
    assert conflict.status_code == 409


def test_list_customer_transfers_filters_by_status(client):
    response = client.get("/customers/1/transfers?status=PAID")

    assert response.status_code == 200
    assert [transfer["id"] for transfer in response.json()] == [2]
