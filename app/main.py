from decimal import Decimal
from datetime import datetime
from enum import Enum
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.database import get_db
from app.fees import MAX_AMOUNT, MIN_AMOUNT, calculate_fee
from app.models import Customer, Recipient, Transfer


class TransferStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class TransferCreate(BaseModel):
    customer_id: int = Field(alias="customerId", gt=0)
    recipient_id: int = Field(alias="recipientId", gt=0)
    amount: Decimal

    model_config = ConfigDict(populate_by_name=True)

    @model_validator(mode="after")
    def validate_amount(self) -> "TransferCreate":
        if not self.amount.is_finite():
            raise ValueError("amount must be finite")
        if not MIN_AMOUNT <= self.amount <= MAX_AMOUNT:
            raise ValueError("amount must be between 10.00 and 1000.00 USD")
        if self.amount.as_tuple().exponent < -2:
            raise ValueError("amount must have no more than two decimal places")
        return self


class TransferResponse(BaseModel):
    id: int
    customer_id: int = Field(serialization_alias="customerId")
    recipient_id: int = Field(serialization_alias="recipientId")
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: TransferStatus
    created_at: datetime = Field(serialization_alias="createdAt")

    model_config = ConfigDict(from_attributes=True)


app = FastAPI(title="Wiremit USD Transfers")


@app.exception_handler(RequestValidationError)
async def invalid_request_handler(request: Request, exc: RequestValidationError):
    errors = "; ".join(error["msg"] for error in exc.errors())
    return JSONResponse(
        status_code=400,
        content={"detail": f"Invalid request: {errors}"},
    )


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database is unavailable")
    return {"status": "ok"}


@app.post("/transfers", response_model=TransferResponse, status_code=201)
def create_transfer(payload: TransferCreate, db: Session = Depends(get_db)):
    customer = db.get(Customer, payload.customer_id)
    if customer is None:
        raise HTTPException(status_code=400, detail="Customer does not exist")

    recipient = db.get(Recipient, payload.recipient_id)
    if recipient is None or recipient.customer_id != customer.id:
        raise HTTPException(
            status_code=400, detail="Recipient does not belong to this customer"
        )

    fee = calculate_fee(payload.amount)
    transfer = Transfer(
        customer_id=customer.id,
        recipient_id=recipient.id,
        amount=payload.amount,
        fee=fee,
        total=payload.amount + fee,
        status=TransferStatus.PENDING.value,
    )
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/transfers/{transfer_id}", response_model=TransferResponse)
def get_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    return transfer


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferResponse)
def cancel_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.status != TransferStatus.PENDING.value:
        raise HTTPException(status_code=409, detail="Only PENDING transfers can be cancelled")

    transfer.status = TransferStatus.CANCELLED.value
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferResponse])
def list_customer_transfers(
    customer_id: int,
    db: Session = Depends(get_db),
    status: Annotated[TransferStatus | None, Query()] = None,
):
    if db.get(Customer, customer_id) is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    query = select(Transfer).where(Transfer.customer_id == customer_id)
    if status is not None:
        query = query.where(Transfer.status == status.value)
    query = query.order_by(Transfer.created_at.desc(), Transfer.id.desc())
    return list(db.scalars(query).all())
