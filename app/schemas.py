
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from decimal import Decimal
from typing import Optional
from datetime import datetime


# Information required to register a customer
class CustomerCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr

class RecipientCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr


class RecipientResponse(BaseModel):
    id: int
    customer_id: int
    full_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)

# Information returned about a customer
class CustomerResponse(BaseModel):
    id: int
    full_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


# Information required to create a transfer
class TransferCreate(BaseModel):
    customerId: int
    recipientId: int
    amount: Decimal = Field(
        ...,
        ge=10,
        le=1000,
        decimal_places=2
    )


# Information returned when a transfer is requested
class TransferResponse(BaseModel):
    id: int
    customer_id: int
    recipient_id: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Optional transfer status filter
class TransferFilter(BaseModel):
    status: Optional[str] = None
