-- (a) PENDING transfers older than one hour, with customer and recipient names.
SELECT
    t.id,
    c.name AS customer_name,
    r.name AS recipient_name,
    t.amount,
    t.fee,
    t.total,
    t.created_at
FROM transfers AS t
JOIN customers AS c ON c.id = t.customer_id
JOIN recipients AS r ON r.id = t.recipient_id
WHERE t.status = 'PENDING'
  AND t.created_at < CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY t.created_at ASC;

-- (b) Sum of transfer amounts and fees per customer for the current calendar month.
SELECT
    c.id AS customer_id,
    c.name AS customer_name,
    SUM(t.amount) AS total_transfer_amount,
    SUM(t.fee) AS total_fees
FROM customers AS c
JOIN transfers AS t ON t.customer_id = c.id
WHERE t.created_at >= date_trunc('month', CURRENT_TIMESTAMP)
  AND t.created_at < date_trunc('month', CURRENT_TIMESTAMP) + INTERVAL '1 month'
GROUP BY c.id, c.name
ORDER BY total_transfer_amount DESC, c.id;

-- (c) Customers who have never sent a transfer.
SELECT c.id, c.name
FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM transfers AS t
    WHERE t.customer_id = c.id
)
ORDER BY c.id;
