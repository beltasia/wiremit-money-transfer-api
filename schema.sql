
-- =========================================
-- WIREMIT TRANSFER SERVICE
-- DATABASE STRUCTURE
-- =========================================

-- 1. CUSTOMERS
CREATE TABLE customers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 2. RECIPIENTS
CREATE TABLE recipients (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (customer_id, email)
);

-- 3. TRANSFERS
CREATE TABLE transfers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    recipient_id BIGINT NOT NULL REFERENCES recipients(id) ON DELETE RESTRICT,
    amount NUMERIC(12,2) NOT NULL,
    fee NUMERIC(12,2) NOT NULL,
    total NUMERIC(12,2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT check_transfer_amount
        CHECK (amount >= 10 AND amount <= 1000),

    CONSTRAINT check_transfer_fee
        CHECK (fee >= 2),

    CONSTRAINT check_transfer_total
        CHECK (total = amount + fee),

    CONSTRAINT check_transfer_status
        CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED'))
);

-- 4. INDEXES
CREATE INDEX idx_transfers_customer
    ON transfers(customer_id);

CREATE INDEX idx_transfers_recipient
    ON transfers(recipient_id);

CREATE INDEX idx_transfers_status_created
    ON transfers(status, created_at);
