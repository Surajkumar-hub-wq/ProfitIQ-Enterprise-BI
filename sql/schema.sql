-- PostgreSQL, dedicated ProfitIQ schema; no destructive reset.
CREATE SCHEMA IF NOT EXISTS profitiq;
SET search_path=profitiq;
CREATE TABLE dim_date(date date PRIMARY KEY, year int NOT NULL, quarter int NOT NULL, month_number int NOT NULL, month text NOT NULL, month_start date NOT NULL);
CREATE TABLE dim_branch(branch_id int PRIMARY KEY, branch text NOT NULL, region text NOT NULL);
CREATE TABLE dim_product(product_id int PRIMARY KEY, product text NOT NULL, category text NOT NULL,list_price numeric(14,2) NOT NULL,unit_cost numeric(14,2) NOT NULL);
CREATE TABLE dim_customer(customer_id int PRIMARY KEY, segment text NOT NULL);
CREATE TABLE fact_sales(sale_id bigint PRIMARY KEY,date date NOT NULL REFERENCES dim_date,branch_id int NOT NULL REFERENCES dim_branch,product_id int NOT NULL REFERENCES dim_product,customer_id int NOT NULL REFERENCES dim_customer,quantity int NOT NULL CHECK(quantity>0),returned_units int NOT NULL CHECK(returned_units BETWEEN 0 AND quantity),gross_sales numeric(14,2) NOT NULL,discount_amount numeric(14,2) NOT NULL,refund_amount numeric(14,2) NOT NULL,net_sales numeric(14,2) NOT NULL,cogs numeric(14,2) NOT NULL,CHECK(net_sales=gross_sales-discount_amount-refund_amount),CHECK(net_sales>=0 AND cogs>=0));
CREATE TABLE fact_finance(date date NOT NULL REFERENCES dim_date,branch_id int NOT NULL REFERENCES dim_branch,revenue_budget numeric(14,2) NOT NULL CHECK(revenue_budget>=0),profit_budget numeric(14,2) NOT NULL CHECK(profit_budget>=0),opex numeric(14,2) NOT NULL CHECK(opex>=0),PRIMARY KEY(date,branch_id),CHECK(extract(day from date)=1));
CREATE TABLE fact_inventory(date date NOT NULL REFERENCES dim_date,branch_id int NOT NULL REFERENCES dim_branch,product_id int NOT NULL REFERENCES dim_product,opening_units int NOT NULL,receipts_units int NOT NULL,net_units_sold int NOT NULL,ending_units int NOT NULL,unit_cost numeric(14,2) NOT NULL,opening_value numeric(14,2) NOT NULL,ending_value numeric(14,2) NOT NULL,reorder_point int NOT NULL,PRIMARY KEY(date,branch_id,product_id),CHECK(opening_units+receipts_units-net_units_sold=ending_units),CHECK(ending_units>=0 AND opening_units>=0 AND receipts_units>=0 AND net_units_sold>=0),CHECK(extract(day from date)=1));
CREATE INDEX sales_date_branch ON fact_sales(date,branch_id);
CREATE INDEX sales_product ON fact_sales(product_id);
CREATE INDEX sales_customer ON fact_sales(customer_id);
