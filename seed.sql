
-- =========================================
-- WIREMIT TRANSFER SERVICE
-- SAMPLE DATA
-- =========================================

-- 1. INSERT CUSTOMERS
INSERT INTO customers (full_name, email)
VALUES
    ('Melissa Sibanda', 'melissa@example.com'),
    ('John Moyo', 'john@example.com'),
    ('Sarah Ndlovu', 'sarah@example.com');

-- 2. INSERT RECIPIENTS
INSERT INTO recipients (customer_id, full_name, email)
SELECT c.id, r.full_name, r.email
FROM (
    VALUES
        ('melissa@example.com', 'Peter Sibanda', 'peter@example.com'),
        ('melissa@example.com', 'Mary Sibanda', 'mary@example.com'),
        ('john@example.com', 'David Moyo', 'david@example.com'),
        ('john@example.com', 'Grace Moyo', 'grace@example.com')
) AS r(customer_email, full_name, email)
JOIN customers c ON c.email = r.customer_email;

-- 3. INSERT TRANSFERS
INSERT INTO transfers
    (customer_id, recipient_id, amount, fee, total, status, created_at)
SELECT
    c.id,
    r.id,
    t.amount,
    t.fee,
    t.amount + t.fee,
    t.status,
    t.created_at
FROM (
    VALUES
        ('melissa@example.com', 'peter@example.com', 100.00, 3.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '2 hours'),
        ('melissa@example.com', 'mary@example.com', 50.00, 2.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '3 days'),
        ('melissa@example.com', 'peter@example.com', 200.00, 6.00, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '5 days'),
        ('melissa@example.com', 'mary@example.com', 10.00, 2.00, 'CANCELLED', CURRENT_TIMESTAMP - INTERVAL '8 days'),
        ('melissa@example.com', 'peter@example.com', 500.00, 15.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '10 days'),
        ('melissa@example.com', 'mary@example.com', 75.00, 2.25, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '30 minutes'),
        ('john@example.com', 'david@example.com', 1000.00, 30.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '1 day'),
        ('john@example.com', 'grace@example.com', 25.00, 2.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '3 hours'),
        ('john@example.com', 'david@example.com', 150.00, 4.50, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '12 days'),
        ('john@example.com', 'grace@example.com', 80.00, 2.40, 'CANCELLED', CURRENT_TIMESTAMP - INTERVAL '15 days')
) AS t(customer_email, recipient_email, amount, fee, status, created_at)
JOIN customers c ON c.email = t.customer_email
JOIN recipients r
    ON r.email = t.recipient_email
    AND r.customer_id = c.id;
