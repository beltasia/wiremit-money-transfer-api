
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.models import Customer, Recipient, Transfer
from app.schemas import (
    CustomerCreate,
    CustomerResponse,
    RecipientCreate,
    RecipientResponse,
    TransferCreate,
    TransferResponse
)
from app.fee import calculate_fee


app = FastAPI(
    title="Wiremit Money Transfer API",
    description="A simple money transfer service built with FastAPI and PostgreSQL",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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


# GET ALL CUSTOMERS
@app.get("/customers")
def get_customers(db: Session = Depends(get_db)):
    customers = db.query(Customer).order_by(Customer.id).all()

    return [
        {
            "id": customer.id,
            "full_name": customer.full_name,
            "email": customer.email
        }
        for customer in customers
    ]
# REGISTER A NEW CUSTOMER
@app.post(
    "/customers",
    response_model=CustomerResponse,
    status_code=201
)
def register_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db)
):
    # Check whether the email is already registered
    existing_customer = db.query(Customer).filter(
        Customer.email == customer_data.email
    ).first()

    if existing_customer:
        raise HTTPException(
            status_code=409,
            detail="A customer with this email already exists"
        )

    # Create the new customer
    new_customer = Customer(
        full_name=customer_data.full_name,
        email=customer_data.email
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return new_customer


# GET A CUSTOMER'S RECIPIENTS
@app.get("/customers/{customer_id}/recipients")
def get_recipients(customer_id: int, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    recipients = db.query(Recipient).filter(
        Recipient.customer_id == customer_id
    ).order_by(Recipient.id).all()

    return [
        {
            "id": recipient.id,
            "full_name": recipient.full_name,
            "email": recipient.email
        }
        for recipient in recipients
    ]
# REGISTER A NEW RECIPIENT
@app.post(
    "/customers/{customer_id}/recipients",
    response_model=RecipientResponse,
    status_code=201
)
def register_recipient(
    customer_id: int,
    recipient_data: RecipientCreate,
    db: Session = Depends(get_db)
):
    # Check whether the customer exists
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Check for duplicate recipient email under this customer
    existing_recipient = db.query(Recipient).filter(
        Recipient.customer_id == customer_id,
        Recipient.email == recipient_data.email
    ).first()

    if existing_recipient:
        raise HTTPException(
            status_code=409,
            detail="This recipient email is already registered for this customer"
        )

    # Create the recipient
    new_recipient = Recipient(
        customer_id=customer_id,
        full_name=recipient_data.full_name,
        email=recipient_data.email
    )

    db.add(new_recipient)
    db.commit()
    db.refresh(new_recipient)

    return new_recipient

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
