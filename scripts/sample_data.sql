-- Sample data for Churn Prediction

INSERT INTO customers (customer_id, age, gender, income, tenure_months, total_purchases, 
    avg_order_value, total_spent, days_since_last_purchase, active_days, 
    support_tickets, support_resolution_hours, subscription_type, payment_method, is_active)
VALUES 
('CUST-0001', 35, 'Male', 65000, 24, 45, 89.99, 4049.55, 5, 180, 2, 12, 'Premium', 'Credit Card', true),
('CUST-0002', 28, 'Female', 48000, 12, 18, 65.50, 1179.00, 45, 90, 5, 48, 'Basic', 'PayPal', true),
('CUST-0003', 42, 'Male', 82000, 36, 78, 125.00, 9750.00, 120, 270, 8, 72, 'Enterprise', 'Bank Transfer', false),
('CUST-0004', 31, 'Female', 52000, 18, 32, 72.00, 2304.00, 3, 135, 1, 8, 'Premium', 'Credit Card', true),
('CUST-0005', 45, 'Male', 75000, 48, 95, 150.00, 14250.00, 180, 360, 3, 24, 'Enterprise', 'Bank Transfer', false),
('CUST-0006', 26, 'Female', 38000, 6, 8, 55.00, 440.00, 90, 45, 6, 36, 'Basic', 'PayPal', true),
('CUST-0007', 38, 'Male', 58000, 30, 52, 95.00, 4940.00, 15, 225, 4, 16, 'Premium', 'Credit Card', true),
('CUST-0008', 33, 'Female', 45000, 15, 25, 68.00, 1700.00, 60, 112, 7, 56, 'Basic', 'PayPal', false),
('CUST-0009', 50, 'Male', 90000, 60, 120, 180.00, 21600.00, 210, 450, 1, 6, 'Enterprise', 'Bank Transfer', false),
('CUST-0010', 29, 'Female', 42000, 9, 14, 60.00, 840.00, 30, 67, 4, 28, 'Basic', 'Credit Card', true)
ON CONFLICT (customer_id) DO NOTHING;
