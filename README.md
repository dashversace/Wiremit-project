# Wiremit USD Transfers

Small FastAPI service for USD transfers to a customer's saved recipients.

## Money and fee rules

Amounts are USD decimals with no more than two fractional digits, inclusive from
$10.00 through $1,000.00. The brief refers to a fee table but does not include
its values; this implementation follows the stated formula: fee is 3% of the
amount, rounded half-up to cents, with a $2.00 minimum. The total is amount plus
fee. Money is represented with Python `Decimal` and PostgreSQL `NUMERIC(12, 2)`.

## Run locally

From the project directory, start the API and PostgreSQL services with:

```powershell
docker compose up --build
```

Docker Compose uses local development defaults for the database connection.
Do not use those defaults for a production deployment.

PostgreSQL loads `schema.sql` (including sample data) when its data volume is
created for the first time. The API is available at `http://localhost:8000`.
To reload the schema and sample data after changing the SQL, remove the named
database volume before starting the services again.

Run unit and API tests with:

```powershell
python -m pip install -r requirements.txt
python -m pytest
```

## API

- `GET /health`
- `POST /transfers` with `customerId`, `recipientId`, and `amount`
- `GET /transfers/{id}`
- `PATCH /transfers/{id}/cancel`
- `GET /customers/{id}/transfers` with optional `?status=PENDING`

Transfer status values are `PENDING`, `PAID`, `FAILED`, and `CANCELLED`.
