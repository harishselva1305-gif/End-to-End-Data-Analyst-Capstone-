-- 01_schema.sql : star schema for NorthStar Retail Co. (portable: SQLite / MySQL 8 / PostgreSQL)
-- MySQL users: run "CREATE DATABASE northstar; USE northstar;" first, then this file.

DROP TABLE IF EXISTS fact_support_tickets;
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS dim_campaign;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date_key     INTEGER PRIMARY KEY,          -- YYYYMMDD
    full_date    DATE NOT NULL,
    year         INTEGER, quarter INTEGER, month_num INTEGER,
    month_name   VARCHAR(3), year_month VARCHAR(7),
    day_name     VARCHAR(3), is_weekend INTEGER
);

CREATE TABLE dim_customer (
    customer_id VARCHAR(10) PRIMARY KEY,
    customer_name VARCHAR(50), gender VARCHAR(10), age INTEGER,
    region VARCHAR(10), city VARCHAR(30), signup_date DATE,
    acquisition_channel VARCHAR(20), loyalty_member CHAR(1), age_group VARCHAR(10)
);

CREATE TABLE dim_product (
    product_id VARCHAR(10) PRIMARY KEY,
    product_name VARCHAR(50), category VARCHAR(30), sub_category VARCHAR(30),
    unit_cost DECIMAL(10,2), unit_price DECIMAL(10,2), unit_margin_pct DECIMAL(6,4)
);

CREATE TABLE dim_campaign (
    campaign_id VARCHAR(10) PRIMARY KEY,
    campaign_name VARCHAR(50), channel VARCHAR(20),
    start_date DATE, end_date DATE,
    budget DECIMAL(12,2), spend DECIMAL(12,2),
    impressions INTEGER, clicks INTEGER, conversions INTEGER
);

CREATE TABLE orders (
    order_id VARCHAR(10) PRIMARY KEY,
    customer_id VARCHAR(10) NOT NULL REFERENCES dim_customer(customer_id),
    sales_channel VARCHAR(20), campaign_id VARCHAR(10) REFERENCES dim_campaign(campaign_id),
    discount_pct DECIMAL(4,2), order_status VARCHAR(12), payment_method VARCHAR(10),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key)
);

CREATE TABLE fact_order_items (
    order_item_id VARCHAR(12) PRIMARY KEY,
    order_id VARCHAR(10) NOT NULL REFERENCES orders(order_id),
    customer_id VARCHAR(10) NOT NULL REFERENCES dim_customer(customer_id),
    product_id VARCHAR(10) NOT NULL REFERENCES dim_product(product_id),
    campaign_id VARCHAR(10) REFERENCES dim_campaign(campaign_id),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    sales_channel VARCHAR(20), order_status VARCHAR(12),
    quantity INTEGER, unit_price DECIMAL(10,2), unit_cost DECIMAL(10,2), discount_pct DECIMAL(4,2),
    gross_revenue DECIMAL(12,2), net_revenue DECIMAL(12,2), cost DECIMAL(12,2), profit DECIMAL(12,2),
    is_revenue INTEGER                          -- 1 = order Completed (revenue recognised)
);

CREATE TABLE fact_support_tickets (
    ticket_id VARCHAR(10) PRIMARY KEY,
    customer_id VARCHAR(10) NOT NULL REFERENCES dim_customer(customer_id),
    order_id VARCHAR(10) NOT NULL REFERENCES orders(order_id),
    ticket_category VARCHAR(20), priority VARCHAR(10),
    resolution_hours DECIMAL(8,1), csat_score INTEGER, ticket_status VARCHAR(10),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key)
);

CREATE INDEX ix_fact_cust  ON fact_order_items(customer_id);
CREATE INDEX ix_fact_date  ON fact_order_items(date_key);
CREATE INDEX ix_fact_prod  ON fact_order_items(product_id);
CREATE INDEX ix_orders_cust ON orders(customer_id);
