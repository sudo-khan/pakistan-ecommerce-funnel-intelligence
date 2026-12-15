DROP TABLE IF EXISTS fact_order_items CASCADE;
DROP TABLE IF EXISTS fact_funnel_sessions CASCADE;
DROP TABLE IF EXISTS dim_customers CASCADE;
DROP TABLE IF EXISTS dim_products CASCADE;
DROP TABLE IF EXISTS dim_channels CASCADE;

CREATE TABLE dim_channels (
    channel_id INT PRIMARY KEY,
    channel_name VARCHAR(100) NOT NULL,
    avg_cac_pkr NUMERIC(10,2) NOT NULL
);

CREATE TABLE dim_products (
    product_id INT PRIMARY KEY,
    sku VARCHAR(30) NOT NULL,
    product_name VARCHAR(120) NOT NULL,
    category VARCHAR(60) NOT NULL,
    unit_cost_pkr NUMERIC(10,2) NOT NULL,
    retail_price_pkr NUMERIC(10,2) NOT NULL
);

CREATE TABLE dim_customers (
    customer_id INT PRIMARY KEY,
    city VARCHAR(50) NOT NULL,
    acquisition_channel_id INT REFERENCES dim_channels(channel_id),
    acquisition_date DATE NOT NULL
);

CREATE TABLE fact_funnel_sessions (
    session_id INT PRIMARY KEY,
    session_timestamp TIMESTAMP NOT NULL,
    customer_id INT REFERENCES dim_customers(customer_id),
    channel_id INT REFERENCES dim_channels(channel_id),
    viewed_product INT NOT NULL,
    added_to_cart INT NOT NULL,
    reached_checkout INT NOT NULL,
    completed_order INT NOT NULL,
    order_id INT NULL,
    payment_method VARCHAR(40) NULL,
    delivery_status VARCHAR(40) NULL
);

CREATE TABLE fact_order_items (
    order_item_id INT PRIMARY KEY,
    order_id INT NOT NULL,
    session_id INT REFERENCES fact_funnel_sessions(session_id),
    customer_id INT REFERENCES dim_customers(customer_id),
    product_id INT REFERENCES dim_products(product_id),
    quantity INT NOT NULL,
    gross_revenue_pkr NUMERIC(12,2) NOT NULL,
    cogs_pkr NUMERIC(12,2) NOT NULL,
    shipping_fee_pkr NUMERIC(10,2) NOT NULL,
    net_margin_pkr NUMERIC(12,2) NOT NULL
);

CREATE INDEX idx_sess_cust ON fact_funnel_sessions(customer_id);
CREATE INDEX idx_sess_pay ON fact_funnel_sessions(payment_method);
CREATE INDEX idx_items_order ON fact_order_items(order_id);
CREATE INDEX idx_items_prod ON fact_order_items(product_id);
