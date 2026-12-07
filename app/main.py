
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.models import Customer, Recipient, Transfer
from app.schemas import TransferCreate, TransferResponse
from app.fee import calculate_fee


app = FastAPI(
    title="Wiremit Money Transfer API",
    description="A simple money transfer service built with FastAPI and PostgreSQL",
    version="1.0.0"
)


# HANDLE INVALID INPUT
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=400,
        content={
            "detail": jsonable_encoder(exc.errors())
        }
    )


# 1. HEALTH CHECK
@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "ok",
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "database": "unavailable"
            }
        )


# 2. CREATE A TRANSFER
@app.post(
    "/transfers",
    response_model=TransferResponse,
    status_code=201
)
def create_transfer(
    transfer_data: TransferCreate,
    db: Session = Depends(get_db)
):
    # Check that the customer exists
    customer = db.query(Customer).filter(
        Customer.id == transfer_data.customerId
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail="Customer does not exist"
        )

    # Check that the recipient belongs to this customer
    recipient = db.query(Recipient).filter(
        Recipient.id == transfer_data.recipientId,
        Recipient.customer_id == transfer_data.customerId
    ).first()

    if recipient is None:
        raise HTTPException(
            status_code=400,
            detail="Recipient does not exist or does not belong to this customer"
        )

    # Calculate fee and total
    fee = calculate_fee(transfer_data.amount)
    total = transfer_data.amount + fee

    # Create the transfer
    new_transfer = Transfer(
        customer_id=transfer_data.customerId,
        recipient_id=transfer_data.recipientId,
        amount=transfer_data.amount,
        fee=fee,
        total=total,
        status="PENDING"
    )

    db.add(new_transfer)
    db.commit()
    db.refresh(new_transfer)

    return new_transfer


# 3. GET A TRANSFER BY ID
@app.get(
    "/transfers/{transfer_id}",
    response_model=TransferResponse
)
def get_transfer(
    transfer_id: int,
    db: Session = Depends(get_db)
):
    transfer = db.query(Transfer).filter(
        Transfer.id == transfer_id
    ).first()

    if transfer is None:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found"
        )

    return transfer


# 4. CANCEL A PENDING TRANSFER
@app.patch(
    "/transfers/{transfer_id}/cancel",
    response_model=TransferResponse
)
def cancel_transfer(
    transfer_id: int,
    db: Session = Depends(get_db)
):
    transfer = db.query(Transfer).filter(
        Transfer.id == transfer_id
    ).first()

    if transfer is None:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found"
        )

    if str(transfer.status) != "PENDING":
        raise HTTPException(
            status_code=409,
            detail="Only pending transfers can be cancelled"
        )

    setattr(transfer, "status", "CANCELLED")

    db.commit()
    db.refresh(transfer)

    return transfer


# 5. GET A CUSTOMER'S TRANSFERS
@app.get(
    "/customers/{customer_id}/transfers",
    response_model=list[TransferResponse]
)
def get_customer_transfers(
    customer_id: int,
    transfer_status: Optional[str] = Query(
        default=None,
        alias="status"
    ),
    db: Session = Depends(get_db)
):
    # Check that the customer exists
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    query = db.query(Transfer).filter(
        Transfer.customer_id == customer_id
    )

    # Apply optional status filter
    if transfer_status is not None:
        filter_status = transfer_status.upper()

        allowed_statuses = [
            "PENDING",
            "PAID",
            "FAILED",
            "CANCELLED"
        ]

        if filter_status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid transfer status"
            )

        query = query.filter(
            Transfer.status == filter_status
        )

    # Return newest transfers first
    return query.order_by(
        Transfer.created_at.desc()
    ).all()
