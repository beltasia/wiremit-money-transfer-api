from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func
)
from app.database import Base


# CUSTOMER TABLE
class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())


# RECIPIENT TABLE
class Recipient(Base):
    __tablename__ = "recipients"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)
    customer_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("customers.id"),
        nullable=False
    )
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("customer_id", "email"),
    )


# TRANSFER TABLE
class Transfer(Base):
    __tablename__ = "transfers"

    id = Column(BigInteger, primary_key=True, index=True)

    customer_id = Column(
        BigInteger,
        ForeignKey("customers.id"),
        nullable=False
    )

    recipient_id = Column(
        BigInteger,
        ForeignKey("recipients.id"),
        nullable=False
    )

    amount = Column(Numeric(12, 2), nullable=False)
    fee = Column(Numeric(12, 2), nullable=False)
    total = Column(Numeric(12, 2), nullable=False)

    status = Column(
        String(20),
        nullable=False,
        server_default="PENDING"
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint(
            "amount >= 10 AND amount <= 1000",
            name="check_transfer_amount"
        ),
        CheckConstraint("fee >= 2", name="check_transfer_fee"),
        CheckConstraint(
            "total = amount + fee",
            name="check_transfer_total"
        ),
        CheckConstraint(
            "status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')",
            name="check_transfer_status"
        ),
    )
