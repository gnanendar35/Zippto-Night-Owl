
-- ============================================================
-- ZIPPTО NIGHT OWL
-- DATABASE SETUP AND INDEXES
-- ============================================================

-- Verify orders table
SELECT COUNT(*) AS total_orders
FROM orders;

-- Verify refunds table
SELECT COUNT(*) AS total_refunds
FROM refunds;

-- Create indexes for faster analysis

CREATE INDEX IF NOT EXISTS idx_orders_status
ON orders(status);

CREATE INDEX IF NOT EXISTS idx_orders_city
ON orders(city);

CREATE INDEX IF NOT EXISTS idx_orders_customer
ON orders(customer_id);

CREATE INDEX IF NOT EXISTS idx_orders_created_at
ON orders(created_at);

CREATE INDEX IF NOT EXISTS idx_refunds_original_order
ON refunds(original_order_id);

CREATE INDEX IF NOT EXISTS idx_refunds_city
ON refunds(city);

-- Create delivered orders view

DROP VIEW IF EXISTS delivered_orders;

CREATE VIEW delivered_orders AS
SELECT *
FROM orders
WHERE status = 'DELIVERED'
AND is_test = 0;

-- Create valid business orders view

DROP VIEW IF EXISTS business_orders;

CREATE VIEW business_orders AS
SELECT *
FROM orders
WHERE is_test = 0;

-- Database setup completed
