
from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from typing import Optional
from datetime import datetime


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


# Information returned about a customer
class CustomerResponse(BaseModel):
    id: int
    full_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


# Optional transfer status filter
class TransferFilter(BaseModel):
    status: Optional[str] = None
