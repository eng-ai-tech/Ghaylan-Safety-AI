-- Databricks SQL / Databricks Runtime 11.3 LTS or newer.
-- شغّل الأوامر بالترتيب في جلسة واحدة جديدة. كل العروض مؤقتة وتنتهي بانتهاء الجلسة.
-- العينة افتراضية بالدولار. كل طلب يمثل منتجاً واحداً. المرتجعات خارج هذا المثال.
-- هذه محاكاة منطقية للطبقات، ولا تنشئ جداول دائمة أو سجل إصدارات.
CREATE OR REPLACE TEMP VIEW bronze_orders AS
SELECT * FROM VALUES
 (1,1001,'2026-01-01','Headphones',120,'Completed'),
 (2,1001,'2026-01-01','Headphones',120,'Completed'),
 (3,1002,'01/01/2026','Mouse',80,'Completed'),
 (4,1003,'02/01/2026','Keyboard',150,'Completed'),
 (5,1004,'2026-01-02','Cable',NULL,'Completed'),
 (6,1005,'2026-01-02','Case',-30,'Completed'),
 (7,1006,'2026-01-03','Headphones',120,'Completed'),
 (8,1007,'2026-01-03','Speaker',180,'Completed'),
 (9,1008,'2026-01-03','Mouse',60,'Cancelled')
AS t(event_id,order_id,raw_date,product,amount,status);

-- Normalize both supported formats. Quarantine invalid dates instead of guessing.
CREATE OR REPLACE TEMP VIEW checked_orders AS
WITH parsed AS (
 SELECT *, CAST(COALESCE(
   try_to_timestamp(raw_date,'yyyy-MM-dd'),
   try_to_timestamp(raw_date,'dd/MM/yyyy')) AS DATE) AS order_date
 FROM bronze_orders
), ranked AS (
 SELECT *, ROW_NUMBER() OVER (
   PARTITION BY order_id,order_date,product,amount,status
   ORDER BY event_id) AS rn
 FROM parsed
)
SELECT *, CASE
 WHEN order_date IS NULL THEN 'Bad date'
 WHEN amount IS NULL THEN 'Missing'
 WHEN amount <= 0 THEN 'Nonpositive'
 WHEN rn > 1 THEN 'Duplicate'
 ELSE 'Valid' END AS quality
FROM ranked;

-- Audit: 9 rows. One duplicate, two invalid sales, six valid rows.
SELECT event_id,order_id,raw_date,amount,quality FROM checked_orders ORDER BY event_id;
SELECT SUM(amount) AS before_dedup_usd FROM checked_orders
 WHERE quality IN ('Valid','Duplicate') AND status='Completed';

CREATE OR REPLACE TEMP VIEW silver_orders AS
SELECT order_id,order_date,product,amount,status
FROM checked_orders WHERE quality='Valid';
SELECT * FROM silver_orders ORDER BY order_id;

-- Slide 12. USD 200, 150, 300.
CREATE OR REPLACE TEMP VIEW gold_daily AS
SELECT order_date AS sales_day,
       SUM(amount) AS total_sales
FROM silver_orders
WHERE status = 'Completed'
GROUP BY order_date;
SELECT * FROM gold_daily ORDER BY sales_day;

-- Dashboard: 650 USD / 5 completed orders = 130 USD.
SELECT SUM(amount) AS revenue_usd, COUNT(*) AS orders,
       AVG(amount) AS avg_order_usd
FROM silver_orders WHERE status='Completed';

SELECT product,SUM(amount) AS revenue_usd FROM silver_orders
WHERE status='Completed' GROUP BY product ORDER BY revenue_usd DESC;

-- Live query, identical to the projected demonstration.
SELECT order_date AS sales_day,
       SUM(amount) AS total_sales
FROM silver_orders
WHERE status = 'Completed'
GROUP BY order_date
ORDER BY sales_day;
